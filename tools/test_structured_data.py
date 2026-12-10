import json
import unittest

from structured_data import (
    AppListing,
    PageAddress,
    SiteIdentity,
    build_page_graph,
    encode_for_script_element,
)

IDENTITY = SiteIdentity("https://example.test", "hello@example.test")
LISTING = AppListing("LifestyleApplication", ("iOS", "Android"))
ADDRESS = PageAddress("https://example.test/ko/patients", "ko")


class EncodeForScriptElementTest(unittest.TestCase):
    def test_markup_that_would_end_or_alter_the_script_is_escaped(self):
        graph = {"name": "</script><!--<script>"}
        encoded = encode_for_script_element(graph)
        self.assertNotIn("<", encoded)
        self.assertEqual(json.loads(encoded), graph)

    def test_korean_stays_readable(self):
        encoded = encode_for_script_element({"name": "피부 변화 기록 앱"})
        self.assertIn("피부 변화 기록 앱", encoded)


class BuildPageGraphTest(unittest.TestCase):
    def test_page_without_listing_describes_only_the_organization(self):
        graph = build_page_graph(IDENTITY, None, {}, ADDRESS)
        self.assertEqual([node["@type"] for node in graph["@graph"]], ["Organization"])

    def test_app_page_without_app_strings_stops_the_build(self):
        with self.assertRaises(KeyError):
            build_page_graph(IDENTITY, LISTING, {}, ADDRESS)

    def test_app_lists_its_operating_systems(self):
        page_strings = {"app": {"name": "Elowa", "description": "A skin tracker."}}
        graph = build_page_graph(IDENTITY, LISTING, page_strings, ADDRESS)
        app = graph["@graph"][1]
        self.assertEqual(app["operatingSystem"], "iOS, Android")
        self.assertEqual(app["@id"], "https://example.test/ko/patients#app")


if __name__ == "__main__":
    unittest.main()
