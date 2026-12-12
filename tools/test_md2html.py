import unittest

from md2html import convert, inline


class EmailLinkTest(unittest.TestCase):
    def test_korean_particle_stays_outside_the_link(self):
        self.assertEqual(
            inline("hello.elowa@gmail.com으로 보내 주세요"),
            '<a href="mailto:hello.elowa@gmail.com">hello.elowa@gmail.com</a>으로 보내 주세요',
        )

    def test_english_address_before_a_period(self):
        self.assertEqual(
            inline("Write to hello.elowa@gmail.com."),
            'Write to <a href="mailto:hello.elowa@gmail.com">hello.elowa@gmail.com</a>.',
        )


class TableAccessibilityTest(unittest.TestCase):
    TABLE = "## Vendors\n\n| | Country |\n|---|---|\n| GitHub | United States |"

    def test_keyboard_users_can_scroll_a_wide_table(self):
        html, _ = convert(self.TABLE)
        self.assertIn('<div class="table-wrap" role="region" aria-labelledby="vendors" tabindex="0">', html)

    def test_table_before_any_heading_has_no_dangling_label(self):
        html, _ = convert("| Item | Country |\n|---|---|\n| GitHub | United States |")
        self.assertNotIn("aria-labelledby", html)

    def test_blank_corner_cell_is_not_announced_as_a_header(self):
        html, _ = convert(self.TABLE)
        self.assertIn('<thead><tr><td></td><th scope="col">Country</th></tr></thead>', html)


if __name__ == "__main__":
    unittest.main()
