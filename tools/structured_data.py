"""Schema.org JSON-LD for the site's pages.

Every page describes the organization. A page that presents an app also
describes that app, in the page's language, with the words its strings give
(pages.<key>.app). An app page that has no app strings gets no app node.
"""
import json
from dataclasses import dataclass

SCHEMA_CONTEXT = "https://schema.org"
ORGANIZATION_NAME = "Elowa"
LOGO_PATH = "/assets/img/apple-touch-icon.png"
APP_OPERATING_SYSTEMS = "iOS, Android"


@dataclass(frozen=True)
class SiteIdentity:
    site_url: str
    contact_email: str

    @property
    def organization_id(self):
        return f"{self.site_url}/#organization"


@dataclass(frozen=True)
class AppListing:
    category: str


def organization(identity):
    return {
        "@type": "Organization",
        "@id": identity.organization_id,
        "name": ORGANIZATION_NAME,
        "url": f"{identity.site_url}/",
        "logo": identity.site_url + LOGO_PATH,
        "email": identity.contact_email,
    }


def software_application(identity, listing, app_strings, page_address, lang):
    return {
        "@type": "SoftwareApplication",
        "@id": f"{page_address}#app",
        "name": app_strings["name"],
        "description": app_strings["description"],
        "applicationCategory": listing.category,
        "operatingSystem": APP_OPERATING_SYSTEMS,
        "url": page_address,
        "inLanguage": lang,
        "publisher": {"@id": identity.organization_id},
    }


def page_graph(identity, listing, page_strings, page_address, lang):
    nodes = [organization(identity)]
    if listing and "app" in page_strings:
        nodes.append(software_application(identity, listing, page_strings["app"], page_address, lang))
    return {"@context": SCHEMA_CONTEXT, "@graph": nodes}


def to_script_json(graph):
    # A "</script>" inside a string would end the script element early.
    return json.dumps(graph, ensure_ascii=False, indent=2).replace("</", "<\\/")
