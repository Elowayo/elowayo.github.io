# elowayo.github.io

Public site for **Elowa**: the clinics page (home), the patients page, the
legal documents (Privacy Policy, Terms of Service), and the account deletion
page, in English and Korean.
Static HTML rendered from Jinja2 templates by a small Python script and
deployed to GitHub Pages by GitHub Actions. Live at https://www.elowa.ca.

```
site.json                    published languages and form endpoints
src/layouts/base.html        the page shell: <head>, header, footer
src/partials/                header, footer, language switch, forms, phone preview, icons
src/pages/                   one template per page (home, patients, legal, delete-account)
src/sections/                the sections each page is built from (clinics/, patients/)
src/root/                    sitemap.xml and robots.txt, written to the site root
src/strings/<lang>.json      every word on the pages, per language
tools/build.py               renders src/ into _site/
tools/md2html.py             the tiny markdown converter for the legal pages
tools/structured_data.py     the schema.org JSON-LD each page carries
tools/serve.py               local preview that serves /privacy like Pages does
tools/render_og_images.py    renders design/og/ into the assets/img/og/ share images
tools/render_favicon_ico.py  renders favicon.svg into favicon.ico
assets/css/site.css          palette, type, header, footer and shared parts
assets/css/clinics.css       home page sections
assets/css/patients.css      patients page sections
assets/css/legal.css         privacy, terms and account deletion pages
assets/js/interactions.js    compare slider, align toggle, scroll effects, form sending
assets/js/toc.js             the legal-page contents list
assets/img/logo.svg          the "Profile & Glow" mark
assets/img/favicon.svg       the mark trimmed for browser tabs (favicon.ico is its fallback)
assets/img/elo.svg           Elo, the mascot
assets/img/og/               Open Graph share images, one per page and language
design/og/og-images.html     the source the share images are rendered from
content/                     legal markdown, copied in at build time (not committed)
.github/workflows/deploy.yml build + deploy to Pages
.github/workflows/ci.yml     tests + build on pull requests (no deploy)
.github/actions/legal-docs/  legal-document checkout shared by both workflows
```

To change markup, edit `src/`; to change wording, edit `src/strings/`. To add
a page, add its template under `src/pages/`, its strings under `pages` in each
`src/strings/<lang>.json`, and a `Page(...)` entry in `PAGES` in
`tools/build.py`.

## URLs

| Page | English | Korean |
|---|---|---|
| Home (for clinics) | `/` | `/ko/` |
| For patients | `/patients` | `/ko/patients` |
| Privacy Policy | `/privacy` | `/ko/privacy` |
| Terms of Service | `/terms` | `/ko/terms` |
| Delete your account | `/delete-account` | `/ko/delete-account` |

Every link on the site uses these extensionless addresses, and so do the
canonical and `hreflang` tags. The files are still `index.html`,
`privacy.html` and `terms.html`, and GitHub Pages serves `privacy.html` for
`/privacy`, so the old `.html` addresses keep working. English stays at the
root because shipped apps link there (`terms.html#5a-usage-measurement`). Every page carries
`<html lang>`, `hreflang` alternates, and "EN · 한국어" links in the header
that go to the same page in the other language. There is no automatic
redirect by browser language. `/sitemap.xml` lists every page in every
published language with the same `hreflang` alternates (x-default is
English), and `/robots.txt` allows all crawlers and points to it; adding a
page to `PAGES` adds it to the sitemap.

Every page carries schema.org JSON-LD in its `<head>`: the Organization, plus,
on a page whose `Page(...)` has an `app_listing`, a SoftwareApplication named
and described by that page's `app` strings (the build stops if they are
missing). The `app_listing` sets the app's category and operating systems:
both apps are iOS only until the Android app is out. There is no
FAQPage: the site has no FAQ, and Google only accepts FAQ markup that matches
one on the page.

The usage-measurement section has the id `5a-usage-measurement` in
both languages (the app links `terms.html#5a-usage-measurement`); other
heading ids come from the heading text.

## Where the documents come from

The source of truth is the private app repo, `Elowayo/Elowa`, on `main`:

| App repo file | Copied to |
|---|---|
| `Terms of Service.md` | `content/terms-of-service.md` |
| `Privacy Policy.md` | `content/privacy-policy.md` |
| `Terms of Service.ko.md` | `content/terms-of-service.ko.md` |
| `Privacy Policy.ko.md` | `content/privacy-policy.ko.md` |

`.github/workflows/deploy.yml` checks out those four files, copies them into
`content/`, installs `requirements.txt`, runs the tests and `tools/build.py`, and deploys `_site/` to Pages. The
checkout and copy live in `.github/actions/legal-docs/`. It runs when:

- something is pushed to `main` here,
- it is started by hand (Actions → Deploy site → Run workflow),
- the app repo sends a `legal-docs-updated` `repository_dispatch`. The app
  repo's `.github/workflows/legal-docs-dispatch.yml` does that whenever one of
  the four files changes on its `main`.

`.github/workflows/ci.yml` (the **CI** check) runs the same checkout, tests
and build on every pull request to `main`, and never deploys. Both workflows
pin Python 3.9 to match local development, so syntax newer than 3.9 fails in
CI instead of only on a developer's machine. Pull requests from forks and
Dependabot get no secrets: CI then skips the legal checkout, the built-site
tests and the build, runs the remaining tests, and leaves a notice saying so.

Generated HTML and the copied markdown are not committed: the workflow
rebuilds them on every deploy, so a committed copy could only go stale.

`tools/build.py` removes text that must not appear on a live page but stays in
the markdown: HTML comments (the Korean drafts open with internal drafting
notes in one), the Korean "초안 — 게시 전" draft notice, the "starting draft / not reviewed by a licensed attorney"
footnote, and the aside in Terms §13 about BC arbitration language.

## Publishing a language

`site.json` lists the published languages:

```json
{ "published_languages": ["en"] }
```

A language not listed is not built at all, and the switcher does not offer
it; with only one language the switcher and `hreflang` links are left out.
`en` must always stay listed.

The Korean documents are drafts (their header says 게시 금지) until legal
review and the vendor contacts are done (Elowa-0dm.9). To publish Korean
after that:

1. Finish the review and merge the final `.ko.md` files to the app's `main`.
   The draft notice (`> **초안 — 게시 전.** …`) and the leading `<!-- … -->`
   notes are stripped by `tools/build.py`, so they never reach the site.
2. Here, change `site.json` to `["en", "ko"]` and merge to `main`. The push
   deploys the site with `/ko/` pages and the switcher.

## App Store link

The patients page sends iPhone users to `app_store_url` in `site.json` and
takes waitlist sign-ups for Android only. The build stops while the address is
empty or is not on `https://apps.apple.com/`. On an Android phone
`assets/js/interactions.js` shows the waitlist form first and the App Store as
a link under it; everywhere else the form opens from a button.

`assets/img/badges/app-store-<lang>.svg` are Apple's official badges, unmodified,
from `https://tools.applemediaservices.com/api/badges/download-on-the-app-store/black/<en-us|ko-kr>`.
Publishing another language needs its badge and `get_app.badge_width`. Apple's
guidelines do not allow recolouring or redrawing them.

## Forms

The demo form (home) and the waitlist forms (patients) post to the URLs in
`site.json`:

```json
"form_endpoints": { "demo": "", "waitlist": "" }
```

Any service that accepts a form POST and answers JSON works (Formspree, for
example). While an endpoint is empty the build prints a warning and the form
says it isn't connected yet instead of sending. Each form sends a hidden
`form` and `language` field (the waitlist also `device`, always `Android`), plus a `_gotcha` field that only bots fill in.
The Privacy Policy must name the form service before an endpoint goes live.

Under each form a short notice (`forms.<form>.notice` in the strings) says
what is collected, why and for how long, and links to Privacy Policy §12
(`/privacy#12-website`). That id is fixed in `STABLE_IDS` in
`tools/build.py`; keep the notice in step with §12.1, §12.4 and §12.5, and
update `STABLE_IDS` if the §12 heading changes.

## Session by session on phones

At 760px and below, the home page shows Session 1 next to a session the visitor
taps. Wider screens fade through the sessions on scroll. To bring the scroll
version back on phones, set `sessions_on_mobile` in `src/pages/home.html` to
`"scroll"`; nothing else needs to change.

## Photos

Every photo on the two pages is an element with the class `photo` and a slot
class. `assets/css/site.css` gives each slot its file in `assets/img/photos/`:

| Slot | File |
|---|---|
| `photo--s1` (session 1) | `before.webp` |
| `photo--s2` … `photo--s5` (sessions 2–5) | `after-1.webp` … `after-4.webp` |
| `photo--s6` (all treatments, visit 9; home page) | `after-5.webp` |
| `photo--neck-before`, `photo--neck-after` (also `arms`, `abdomen`, `thighs`; 3:4, 600 x 800) | `neck-before.webp`, `neck-after.webp`, … |
| `photo--s4-tilted` (session 4 as shot, in the alignment demo) | `after-3-tilted.webp` |
| `photo--left`, `photo--right` (side poses, session 5) | `after-4-left.webp`, `after-4-right.webp` |

To replace a photo, overwrite its file; the markup and CSS do not change. Keep
the front photos in the same framing so the compare slider lines up, and convert
with `cwebp -q 78 in.png -o out.webp`, which also drops the EXIF metadata. Use
approved photos only. `after-3-tilted.webp` has 100px of extra
backdrop on each side so no edge shows when it rotates; replacing it also means
updating the eye position and rotation in `.align-demo__tilted` (`assets/css/clinics.css`).

## Build and preview locally

```bash
cp "../Elowa/Terms of Service.md" content/terms-of-service.md
cp "../Elowa/Privacy Policy.md" content/privacy-policy.md
cp "../Elowa/Terms of Service.ko.md" content/terms-of-service.ko.md
cp "../Elowa/Privacy Policy.ko.md" content/privacy-policy.ko.md
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tools
.venv/bin/python tools/build.py
.venv/bin/python tools/serve.py
```

`tools/serve.py` (port 4173, or `PORT`) serves `/privacy` from `privacy.html` as Pages
does; `python3 -m http.server` does not, so the site's links 404 there.

## One-time setup (manual)

These are repository settings and secrets; the workflows cannot set them up.
Do them in this order, before merging the PR that removed the committed HTML
(until Pages builds from Actions, the old branch build would serve a site with
no pages):

1. **Token.** Create a fine-grained personal access token
   (GitHub → Settings → Developer settings → Fine-grained tokens), resource
   owner **Elowayo**, with access to only these repositories:
   - `Elowayo/Elowa` — **Contents: Read-only** (to read the documents),
   - `Elowayo/elowayo.github.io` — **Contents: Read and write** (needed to
     send `repository_dispatch`).

   Metadata: Read-only is added automatically. If the organization requires
   approval for fine-grained tokens, approve it under the org's settings.
   Note the expiry date; both workflows fail when it lapses.
2. **Secrets.** Add the token as an Actions secret (Settings → Secrets and
   variables → Actions → New repository secret):
   - in `Elowayo/elowayo.github.io` as `APP_REPO_TOKEN`,
   - in `Elowayo/Elowa` as `SITE_DISPATCH_TOKEN`.

   (Two separate tokens with one permission each also work, and are tidier.)
3. **Pages source.** In `Elowayo/elowayo.github.io`, Settings → Pages →
   Build and deployment → Source: **GitHub Actions**.
4. Merge the PR, or run the workflow by hand (Actions → Deploy site → Run
   workflow), and check https://elowayo.github.io/terms.html.
