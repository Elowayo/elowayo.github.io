"""Schema.org JSON-LD for the site's pages.

Every page describes the organization. A page that presents an app also
describes that app, in the page's language, with the words its strings give
(pages.<key>.app).
"""
import json
from dataclasses import dataclass
from typing import Optional

SCHEMA_CONTEXT = "https://schema.org"
ORGANIZATION_NAME = "Elowa"
LOGO_PATH = "/assets/img/apple-touch-icon.png"
OPERATING_SYSTEM_SEPARATOR = ", "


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
    operating_systems: tuple

    @property
    def operating_system_list(self):
        return OPERATING_SYSTEM_SEPARATOR.join(self.operating_systems)


@dataclass(frozen=True)
class PageAddress:
    url: str
    lang: str

    @property
    def app_id(self):
        return f"{self.url}#app"


def describe_organization(identity):
    return {
        "@type": "Organization",
        "@id": identity.organization_id,
        "name": ORGANIZATION_NAME,
        "url": f"{identity.site_url}/",
        "logo": f"{identity.site_url}{LOGO_PATH}",
        "email": identity.contact_email,
    }


def describe_software_application(identity, listing, app_strings, address):
    return {
        "@type": "SoftwareApplication",
        "@id": address.app_id,
        "name": app_strings["name"],
        "description": app_strings["description"],
        "applicationCategory": listing.category,
        "operatingSystem": listing.operating_system_list,
        "url": address.url,
        "inLanguage": address.lang,
        "publisher": {"@id": identity.organization_id},
    }


def build_page_graph(identity, listing: Optional[AppListing], page_strings, address):
    nodes = [describe_organization(identity)]
    if listing is not None:
        nodes.append(describe_software_application(identity, listing, page_strings["app"], address))
    return {"@context": SCHEMA_CONTEXT, "@graph": nodes}


def encode_for_script_element(graph):
    # Any "<" could open "</script>" or "<!--" and change how the HTML parser
    # reads the script element, so every one is written as its JSON escape.
    return json.dumps(graph, ensure_ascii=False, indent=2).replace("<", "\\u003c")
