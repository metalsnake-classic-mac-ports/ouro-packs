"""Tests of submission.py: python3 -I -m unittest discover -s tools"""

import unittest

import submission

HASH = "0123456789abcdef" * 4


def report(**changes):
    base = {
        "ok": True,
        "sha256": HASH,
        "size": 1_500_000,
        "manifest": {
            "id": "smooth",
            "name": "Smooth Sammy",
            "version": "1.0.0",
            "kind": "mod",
            "authors": ["Jane Doe"],
            "licence": "CC-BY-4.0",
            "description": "More steps.",
            "game": "sammy",
            "port": ">=0.1",
            "scale": 1,
        },
        "catalogue": "sammy 0.1.0",
        "replaced": ["frames/a.png"],
        "added": [],
        "left_out": [],
        "problems": [],
    }
    base.update(changes)
    return base


class Links(unittest.TestCase):
    def test_attachment_and_release(self):
        body = "Here: [smooth.zip](https://github.com/user-attachments/files/123456/smooth.zip) thanks"
        self.assertEqual(submission.pack_link(body), "https://github.com/user-attachments/files/123456/smooth.zip")
        body = "https://github.com/jane/sammy-mod/releases/download/v1.0/smooth-1.0.zip"
        self.assertEqual(submission.pack_link(body), body)

    def test_other_links_are_not_fetched(self):
        for body in [
            "https://example.org/smooth.zip",
            "https://github.com.evil.org/user-attachments/files/1/a.zip",
            "http://github.com/user-attachments/files/1/a.zip",
            "https://github.com/user-attachments/files/1/a.exe",
            "https://github.com/jane/repo/archive/main.zip",
            "",
            None,
        ]:
            self.assertIsNone(submission.pack_link(body), body)

    def test_a_link_stops_at_characters_a_shell_would_read(self):
        body = "https://github.com/user-attachments/files/1/a.zip;rm -rf ~"
        self.assertEqual(submission.pack_link(body), "https://github.com/user-attachments/files/1/a.zip")


class Commands(unittest.TestCase):
    def test_approve_needs_the_hash(self):
        self.assertEqual(submission.command("/approve 0123456789AB"), ("approve", "0123456789ab"))
        self.assertEqual(submission.command("  /approve 0123456789ab looks good"), ("approve", "0123456789ab"))
        self.assertIsNone(submission.command("/approve"))
        self.assertIsNone(submission.command("/approve 0123"))
        self.assertIsNone(submission.command("/approve 0123456789abcd"))
        self.assertIsNone(submission.command("/approved 0123456789ab"))

    def test_reject_and_others(self):
        self.assertEqual(submission.command("/reject Contains the original's title.\nMore text"), ("reject", "Contains the original's title."))
        self.assertEqual(submission.command("/reject"), ("reject", ""))
        self.assertIsNone(submission.command("I think we should /approve 0123456789ab"))
        self.assertIsNone(submission.command(""))


class Texts(unittest.TestCase):
    def test_pack_text_cannot_format_or_mention(self):
        text = submission.markdown_text("[click](https://evil) <img src=x> @someone **bold**\nnext")
        self.assertNotIn("[click](", text)
        self.assertNotIn("<img", text)
        self.assertNotIn("@someone", text)
        self.assertNotIn("\n", text)

    def test_comment_passed(self):
        text = submission.comment(report())
        self.assertIn("passed the checks", text)
        self.assertIn(f"/approve {HASH[:12]}", text)
        self.assertIn("frames/a.png", text)

    def test_comment_failed_has_no_approve_line(self):
        text = submission.comment(report(ok=False, problems=["frames/a.png is 1x1, not 4x3"]))
        self.assertIn("did not pass", text)
        self.assertIn("1x1", text)
        self.assertNotIn("/approve", text)

    def test_comment_without_manifest(self):
        text = submission.comment(report(ok=False, manifest=None, catalogue=None, replaced=[], problems=["pack.toml is missing"]))
        self.assertIn("pack.toml is missing", text)

    def test_long_file_lists_are_cut(self):
        text = submission.comment(report(replaced=[f"frames/{n}.png" for n in range(100)]))
        self.assertIn("and 60 more", text)

    def test_sizes(self):
        self.assertEqual(submission.size_text(1_500_000), "1.5 MB")
        self.assertEqual(submission.size_text(821), "1 KB")
        self.assertEqual(submission.size_text(250_400), "250 KB")

    def test_notes(self):
        text = submission.notes(report(), "7")
        self.assertIn("Submitted in #7", text)
        self.assertIn(HASH, text)


if __name__ == "__main__":
    unittest.main()
