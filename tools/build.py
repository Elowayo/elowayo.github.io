"""Build the Elowa public site into _site/.

    python3 tools/build.py

Page markup lives in src/ as Jinja2 templates, and the words on each page live
in src/strings/<lang>.json. The legal pages are rendered from the markdown in
content/. site.json lists the published languages (a language that is not
listed is not built, and the language switcher does not offer it), the app's
App Store address, and the addresses the demo and waitlist forms post to.

English lives at the site root and every other language under /<lang>/. Pages
are written as index.html, patients.html, privacy.html, terms.html and
delete-account.html, but every link on the site uses the address without the
extension (/, /privacy, /ko/terms): GitHub Pages serves privacy.html for
/privacy. The .html addresses keep working, so links in shipped apps
(terms.html#5a-usage-measurement) do not break.
"""
import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from typing import Optional

from jinja2 import Environment, FileSystemLoader, StrictUndefined

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS_DIR)
from md2html import convert  # noqa: E402
from structured_data import (  # noqa: E402
    AppListing,
    PageAddress,
    SiteIdentity,
    build_page_graph,
    encode_for_script_element,
)

ROOT = os.path.dirname(TOOLS_DIR)
CONTENT_DIR = os.path.join(ROOT, "content")
TEMPLATE_DIR = os.path.join(ROOT, "src")
STRINGS_DIR = os.path.join(TEMPLATE_DIR, "strings")
ASSETS_DIR = os.path.join(ROOT, "assets")
OUT = os.path.join(ROOT, "_site")
SITE_URL = "https://www.elowa.ca"
DEFAULT_LANG = "en"
APP_STORE_URL_PREFIX = "https://apps.apple.com/"
CONTACT_EMAIL = "hello.elowa@gmail.com"
SITE_IDENTITY = SiteIdentity(SITE_URL, CONTACT_EMAIL)
SITEMAP_FILE = "sitemap.xml"
ROBOTS_FILE = "robots.txt"
PRIVACY_WEBSITE_SECTION_ID = "12-website"
SHARE_IMAGE_DIR = "/assets/img/og/"
DEFAULT_SHARE_IMAGE = "og-default.png"
SHARE_IMAGE_WIDTH = 1200
SHARE_IMAGE_HEIGHT = 630
OPEN_GRAPH_LOCALES = {"en": "en_US", "ko": "ko_KR"}
UPDATED_LINE = re.compile(r"^\*\*(?:Last updated|최종 수정일):\*\*\s*(.*)$", re.M)

# Heading -> id overrides so anchors are the same in every language.
# The app links terms.html#5a-usage-measurement; the site's forms link
# privacy#12-website.
STABLE_IDS = {
    "5A. Usage Measurement": "5a-usage-measurement",
    "5A. 사용 데이터 수집": "5a-usage-measurement",
    "12. Our Website": PRIVACY_WEBSITE_SECTION_ID,
    "12. 웹사이트": PRIVACY_WEBSITE_SECTION_ID,
}


@dataclass(frozen=True)
class Page:
    key: str
    output_file: str
    template: str
    is_legal: bool = False
    app_listing: Optional[AppListing] = None
    has_own_share_image: bool = False
    shows_example_faces: bool = False
    is_for_business: bool = False


PAGES = [
    Page("home", "index.html", "pages/home.html", app_listing=AppListing("BusinessApplication", ("iOS",)), has_own_share_image=True, shows_example_faces=True, is_for_business=True),
    Page("patients", "patients.html", "pages/patients.html", app_listing=AppListing("LifestyleApplication", ("iOS",)), has_own_share_image=True, shows_example_faces=True),
    Page("privacy", "privacy.html", "pages/legal.html", is_legal=True),
    Page("terms", "terms.html", "pages/legal.html", is_legal=True),
    Page("delete-account", "delete-account.html", "pages/delete-account.html"),
]


def language_dir(lang):
    return "" if lang == DEFAULT_LANG else f"{lang}/"


def page_url(lang, page_key):
    path = "" if page_key == "home" else page_key
    return f"/{language_dir(lang)}{path}"


def absolute_url(lang, page_key):
    return SITE_URL + page_url(lang, page_key)


def share_image_path(lang, page):
    file_name = f"og-{page.key}-{lang}.png" if page.has_own_share_image else DEFAULT_SHARE_IMAGE
    return SHARE_IMAGE_DIR + file_name


def share_card(lang, strings, page):
    page_strings = strings["pages"][page.key]
    return {
        "image_url": SITE_URL + share_image_path(lang, page),
        "image_alt": page_strings.get("share_image_alt", strings["share_image_alt"]),
        "image_width": SHARE_IMAGE_WIDTH,
        "image_height": SHARE_IMAGE_HEIGHT,
        "locale": OPEN_GRAPH_LOCALES[lang],
    }


def load_strings(lang):
    with open(os.path.join(STRINGS_DIR, f"{lang}.json"), encoding="utf-8") as f:
        return json.load(f)


def load_site_config():
    with open(os.path.join(ROOT, "site.json"), encoding="utf-8") as f:
        return json.load(f)


def published_languages(site_config):
    langs = site_config["published_languages"]
    missing = [l for l in langs if not os.path.exists(os.path.join(STRINGS_DIR, f"{l}.json"))]
    if missing:
        sys.exit(f"site.json: no src/strings/<lang>.json for {missing}")
    if DEFAULT_LANG not in langs:
        sys.exit(f"site.json: '{DEFAULT_LANG}' must stay published (shipped apps link to it)")
    return langs


def clean(md):
    # HTML comments hold internal drafting notes (the Korean drafts open with one).
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S).lstrip()
    # The "초안 — 게시 전" (draft, not in effect) notice the Korean drafts carry
    # for reviewers. A page is only built once its language is published, so
    # the notice is never true on the site.
    md = re.sub(r"^>\s*\*\*초안[^\n]*\n(?:>[^\n]*\n)*\n*", "", md, flags=re.M)
    # Internal drafting commentary that must not appear on a live site:
    # the "not reviewed by an attorney" footnote and the BC-counsel aside in Terms §13.
    md = re.sub(r"\n---\s*\n+\*This document is a starting draft.*$", "\n", md, flags=re.S)
    md = re.sub(r"\n\*\*Two things worth flagging.*?(?=\n## )", "\n", md, flags=re.S)
    return md


def read_legal_markdown(lang, source_file):
    path = os.path.join(CONTENT_DIR, source_file)
    if not os.path.exists(path):
        sys.exit(f"missing {path} (language '{lang}' is published in site.json)")
    with open(path, encoding="utf-8") as f:
        return clean(f.read())


def legal_context(lang, strings, page_key):
    md = read_legal_markdown(lang, strings["pages"][page_key]["src"])
    match = UPDATED_LINE.search(md)
    updated = match.group(1).strip() if match else ""
    body, toc = convert(UPDATED_LINE.sub("", md), STABLE_IDS)
    return {"body": body, "toc": toc, "updated": updated}


def form_endpoints(site_config):
    endpoints = site_config.get("form_endpoints", {})
    for form_name in ("demo", "waitlist"):
        if not endpoints.get(form_name):
            print(f"warning: site.json has no form_endpoints.{form_name}; that form will not send")
    return endpoints


def app_store_url(site_config):
    url = site_config.get("app_store_url", "")
    if not url.startswith(APP_STORE_URL_PREFIX):
        sys.exit(f"site.json: app_store_url must be the app's {APP_STORE_URL_PREFIX} address")
    return url


def create_environment(strings_by_lang, endpoints, store_url):
    # Autoescape is off on purpose: every string comes from this repo, and many
    # carry intended markup (&nbsp;, <br>, the HTML md2html produces).
    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=False,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    env.globals.update(
        url=page_url,
        absolute_url=absolute_url,
        default_lang=DEFAULT_LANG,
        contact_email=CONTACT_EMAIL,
        form_endpoints=endpoints,
        app_store_url=store_url,
        privacy_website_section=PRIVACY_WEBSITE_SECTION_ID,
        languages=[
            {"code": l, "name": s["name"], "short_name": s["short_name"], "open_graph_locale": OPEN_GRAPH_LOCALES[l]}
            for l, s in strings_by_lang.items()
        ],
    )
    return env


def render_structured_data(lang, page, page_strings):
    address = PageAddress(absolute_url(lang, page.key), lang)
    graph = build_page_graph(SITE_IDENTITY, page.app_listing, page_strings, address)
    return encode_for_script_element(graph)


def render_page(env, lang, strings, page):
    page_strings = strings["pages"][page.key]
    context = {
        "lang": lang,
        "page": page.key,
        "shows_example_faces": page.shows_example_faces,
        "is_for_business": page.is_for_business,
        "t": strings,
        "meta": page_strings,
        "share": share_card(lang, strings, page),
        "structured_data": render_structured_data(lang, page, page_strings),
    }
    if page.is_legal:
        context.update(legal_context(lang, strings, page.key))
    return env.get_template(page.template).render(context)


def write(out_dir, lang, output_file, html):
    path = os.path.join(out_dir, language_dir(lang), output_file)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", os.path.relpath(path, out_dir))


def write_site_file(out_dir, file_name, content):
    with open(os.path.join(out_dir, file_name), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", file_name)


def write_crawler_files(env, out_dir):
    sitemap = env.get_template(f"root/{SITEMAP_FILE}").render(pages=[page.key for page in PAGES])
    robots = env.get_template(f"root/{ROBOTS_FILE}").render(sitemap_url=f"{SITE_URL}/{SITEMAP_FILE}")
    write_site_file(out_dir, SITEMAP_FILE, sitemap)
    write_site_file(out_dir, ROBOTS_FILE, robots)


def reset_output(out_dir):
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    shutil.copytree(ASSETS_DIR, os.path.join(out_dir, "assets"))


def build(out_dir=OUT):
    site_config = load_site_config()
    strings_by_lang = {lang: load_strings(lang) for lang in published_languages(site_config)}
    env = create_environment(strings_by_lang, form_endpoints(site_config), app_store_url(site_config))
    reset_output(out_dir)
    for lang, strings in strings_by_lang.items():
        for page in PAGES:
            write(out_dir, lang, page.output_file, render_page(env, lang, strings, page))
    write_crawler_files(env, out_dir)
    print("published languages:", ", ".join(strings_by_lang))


if __name__ == "__main__":
    build()
