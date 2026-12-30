import json
import os
import re
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree

import build

SITEMAP_NAMESPACES = {
    "sitemap": "http://www.sitemaps.org/schemas/sitemap/0.9",
    "xhtml": "http://www.w3.org/1999/xhtml",
}
JSON_LD_SCRIPT = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
HREF = re.compile(r'(?:href|src)="(/[^"#]*)')


def pages_in(site_dir):
    for folder, _, files in os.walk(site_dir):
        for name in files:
            if name.endswith(".html"):
                yield os.path.join(folder, name)


def resolves_on_github_pages(site_dir, url_path):
    target = os.path.join(site_dir, url_path.lstrip("/"))
    if url_path.endswith("/"):
        return os.path.isfile(os.path.join(target, "index.html"))
    return os.path.isfile(target) or os.path.isfile(target + ".html")


def legal_sources_present():
    return all(
        os.path.exists(os.path.join(build.CONTENT_DIR, name))
        for name in ("privacy-policy.md", "terms-of-service.md")
    )


class UrlTest(unittest.TestCase):
    def test_home_is_the_language_root(self):
        self.assertEqual(build.page_url("en", "home"), "/")
        self.assertEqual(build.page_url("ko", "home"), "/ko/")

    def test_pages_have_no_extension(self):
        self.assertEqual(build.page_url("en", "privacy"), "/privacy")
        self.assertEqual(build.page_url("ko", "terms"), "/ko/terms")


class AppStoreUrlTest(unittest.TestCase):
    def test_app_store_address_is_accepted(self):
        url = "https://apps.apple.com/app/id1"
        self.assertEqual(build.app_store_url({"app_store_url": url}), url)

    def test_missing_or_foreign_address_stops_the_build(self):
        for site_config in ({}, {"app_store_url": ""}, {"app_store_url": "https://example.com"}):
            with self.subTest(site_config=site_config), self.assertRaises(SystemExit):
                build.app_store_url(site_config)


class SearchSnippetTest(unittest.TestCase):
    MAX_TITLE_LENGTH = 60
    MAX_DESCRIPTION_LENGTH = 155

    def test_titles_and_descriptions_fit_search_results(self):
        for lang in build.published_languages(build.load_site_config()):
            for page_key, page_strings in build.load_strings(lang)["pages"].items():
                with self.subTest(lang=lang, page=page_key):
                    self.assertLessEqual(len(page_strings["title"]), self.MAX_TITLE_LENGTH)
                    self.assertLessEqual(len(page_strings["desc"]), self.MAX_DESCRIPTION_LENGTH)


@unittest.skipUnless(legal_sources_present(), "content/*.md not copied in; see README")
class BuiltSiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.site_dir = cls.temp_dir.name
        build.build(cls.site_dir)

    @classmethod
    def tearDownClass(cls):
        cls.temp_dir.cleanup()

    def internal_links(self):
        for page in pages_in(self.site_dir):
            with open(page, encoding="utf-8") as f:
                for url_path in HREF.findall(f.read()):
                    yield os.path.relpath(page, self.site_dir), url_path

    def test_page_links_carry_no_html_extension(self):
        for page, url_path in self.internal_links():
            with self.subTest(page=page, link=url_path):
                self.assertFalse(url_path.endswith(".html"))

    def test_every_internal_link_resolves(self):
        for page, url_path in self.internal_links():
            with self.subTest(page=page, link=url_path):
                self.assertTrue(resolves_on_github_pages(self.site_dir, url_path))

    def test_shipped_app_addresses_still_exist(self):
        for name in ("index.html", "privacy.html", "terms.html"):
            self.assertTrue(os.path.isfile(os.path.join(self.site_dir, name)))

    def sitemap_entries(self):
        tree = ElementTree.parse(os.path.join(self.site_dir, build.SITEMAP_FILE))
        return tree.getroot().findall("sitemap:url", SITEMAP_NAMESPACES)

    def test_sitemap_lists_every_page_in_every_language(self):
        languages = build.published_languages(build.load_site_config())
        expected = {build.absolute_url(lang, page.key) for lang in languages for page in build.PAGES}
        listed = {entry.findtext("sitemap:loc", namespaces=SITEMAP_NAMESPACES) for entry in self.sitemap_entries()}
        self.assertEqual(listed, expected)

    def test_sitemap_urls_resolve(self):
        for entry in self.sitemap_entries():
            loc = entry.findtext("sitemap:loc", namespaces=SITEMAP_NAMESPACES)
            with self.subTest(loc=loc):
                self.assertTrue(resolves_on_github_pages(self.site_dir, loc.removeprefix(build.SITE_URL)))

    def test_sitemap_alternates_match_page_hreflang(self):
        languages = build.published_languages(build.load_site_config())
        if len(languages) < 2:
            self.skipTest("one language: no alternates")
        expected_hreflangs = set(languages) | {"x-default"}
        for entry in self.sitemap_entries():
            alternates = entry.findall("xhtml:link", SITEMAP_NAMESPACES)
            with self.subTest(loc=entry.findtext("sitemap:loc", namespaces=SITEMAP_NAMESPACES)):
                self.assertEqual({link.get("hreflang") for link in alternates}, expected_hreflangs)

    def structured_data_nodes(self, lang, page):
        scripts = JSON_LD_SCRIPT.findall(self.read_built_page(lang, page))
        self.assertEqual(len(scripts), 1)
        graph = json.loads(scripts[0])
        self.assertEqual(graph["@context"], "https://schema.org")
        return {node["@type"]: node for node in graph["@graph"]}

    def test_every_page_describes_the_organization(self):
        for lang in build.published_languages(build.load_site_config()):
            for page in build.PAGES:
                with self.subTest(lang=lang, page=page.key):
                    organization = self.structured_data_nodes(lang, page)["Organization"]
                    self.assertEqual(organization["url"], f"{build.SITE_URL}/")
                    self.assertTrue(resolves_on_github_pages(self.site_dir, organization["logo"].removeprefix(build.SITE_URL)))

    def test_app_pages_describe_their_app_in_the_page_language(self):
        for lang in build.published_languages(build.load_site_config()):
            strings = build.load_strings(lang)
            for page in build.PAGES:
                with self.subTest(lang=lang, page=page.key):
                    nodes = self.structured_data_nodes(lang, page)
                    app = nodes.get("SoftwareApplication")
                    if page.app_listing is None:
                        self.assertIsNone(app)
                        continue
                    self.assertIsNotNone(app, "app page has no SoftwareApplication")
                    page_url = build.absolute_url(lang, page.key)
                    app_strings = strings["pages"][page.key]["app"]
                    self.assertEqual(app["@id"], f"{page_url}#app")
                    self.assertEqual(app["url"], page_url)
                    self.assertEqual(app["name"], app_strings["name"])
                    self.assertEqual(app["description"], app_strings["description"])
                    self.assertEqual(app["inLanguage"], lang)
                    self.assertEqual(app["applicationCategory"], page.app_listing.category)
                    self.assertEqual(app["operatingSystem"], page.app_listing.operating_system_list)
                    self.assertEqual(app["publisher"]["@id"], nodes["Organization"]["@id"])

    def read_built_page(self, lang, page):
        path = os.path.join(self.site_dir, build.language_dir(lang), page.output_file)
        with open(path, encoding="utf-8") as f:
            return f.read()

    def test_every_form_links_the_privacy_website_section(self):
        privacy_page = next(page for page in build.PAGES if page.key == "privacy")
        for lang in build.published_languages(build.load_site_config()):
            privacy_link = f'href="{build.page_url(lang, "privacy")}#{build.PRIVACY_WEBSITE_SECTION_ID}"'
            self.assertIn(f'id="{build.PRIVACY_WEBSITE_SECTION_ID}"', self.read_built_page(lang, privacy_page))
            for page in build.PAGES:
                html = self.read_built_page(lang, page)
                with self.subTest(lang=lang, page=page.key):
                    self.assertEqual(html.count("<form"), html.count(privacy_link))

    def test_patients_page_offers_the_app_store_and_an_android_only_waitlist(self):
        patients_page = next(page for page in build.PAGES if page.key == "patients")
        store_link = f'href="{build.load_site_config()["app_store_url"]}"'
        for lang in build.published_languages(build.load_site_config()):
            html = self.read_built_page(lang, patients_page)
            with self.subTest(lang=lang):
                self.assertEqual(html.count(store_link), html.count("data-get-app>"))
                self.assertEqual(html.count('name="device" value="Android"'), html.count("<form"))
                self.assertNotIn('value="iOS"', html)

    def test_pages_with_faces_say_in_the_footer_that_they_are_ai_generated(self):
        for lang in build.published_languages(build.load_site_config()):
            note = build.load_strings(lang)["footer"]["example_faces_note"]
            for page in build.PAGES:
                html = self.read_built_page(lang, page)
                with self.subTest(lang=lang, page=page.key):
                    self.assertEqual('class="photo ' in html, note in html)

    def test_footer_links_account_deletion_except_on_the_business_page(self):
        for lang in build.published_languages(build.load_site_config()):
            link = f'<a href="{build.page_url(lang, "delete-account")}">'
            for page in build.PAGES:
                html = self.read_built_page(lang, page)
                footer = html[html.index("<footer"):]
                with self.subTest(lang=lang, page=page.key):
                    self.assertEqual(link in footer, page.key != "home")

    def meta_content(self, html, attribute, name):
        match = re.search(rf'<meta {attribute}="{re.escape(name)}" content="([^"]*)">', html)
        self.assertIsNotNone(match, f"no {name} meta tag")
        return match.group(1)

    def test_every_page_shares_an_image_that_exists(self):
        for lang in build.published_languages(build.load_site_config()):
            for page in build.PAGES:
                html = self.read_built_page(lang, page)
                with self.subTest(lang=lang, page=page.key):
                    image_url = self.meta_content(html, "property", "og:image")
                    self.assertTrue(resolves_on_github_pages(self.site_dir, image_url.removeprefix(build.SITE_URL)))
                    self.assertTrue(self.meta_content(html, "property", "og:image:alt"))
                    self.assertEqual(self.meta_content(html, "name", "twitter:card"), "summary_large_image")

    def test_app_pages_share_their_own_image_per_language(self):
        for lang in build.published_languages(build.load_site_config()):
            for page in build.PAGES:
                image_url = self.meta_content(self.read_built_page(lang, page), "property", "og:image")
                with self.subTest(lang=lang, page=page.key):
                    self.assertEqual(image_url.endswith(build.DEFAULT_SHARE_IMAGE), not page.has_own_share_image)

    def test_robots_points_to_sitemap(self):
        with open(os.path.join(self.site_dir, build.ROBOTS_FILE), encoding="utf-8") as f:
            robots = f.read()
        self.assertIn(f"Sitemap: {build.SITE_URL}/{build.SITEMAP_FILE}", robots)


if __name__ == "__main__":
    unittest.main()
