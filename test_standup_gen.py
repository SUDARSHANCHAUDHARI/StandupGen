"""Tests for untrusted commit text in standup output. Run: python3 -m unittest -v test_standup_gen"""
import unittest

import standup_gen as sg


class MarkdownEscapeTest(unittest.TestCase):
    def test_specials_escaped(self):
        self.assertEqual(sg.md_escape("a|b`c[d](e)\\f"), "a\\|b\\`c\\[d\\](e)\\\\f")
        self.assertEqual(sg.md_escape("<img src=x onerror=alert(1)> & co"),
                         "&lt;img src=x onerror=alert(1)&gt; &amp; co")

    def test_newlines_and_controls(self):
        self.assertEqual(sg.md_escape("one\ntwo\r\nthree\rfour"), "one two three four")
        self.assertEqual(sg.md_escape("x\x1b[31my\x07"), "x[31my".replace("[", "\\["))

    def test_render_md_escapes_subject_and_repo(self):
        data = {"by_repo": {"evil<b>|repo": [{"hash": "abc1234", "author": "a",
                                                 "subject": "fix\n### injected [link](http://x) <script>"}]},
                "total": 1, "days": 1, "author": ""}
        md = sg.render_md(data)
        self.assertIn("### evil&lt;b&gt;\\|repo", md)
        self.assertNotIn("\n### injected", md)
        self.assertNotIn("<script>", md)
        self.assertIn("\\[link\\](http://x)", md)


class TerminalSafeTest(unittest.TestCase):
    def test_strips_escape_sequences(self):
        self.assertEqual(sg.tty_safe("ok\x1b]0;title\x07\x1b[2Jdone\x9b"), "ok]0;title[2Jdone")
        self.assertEqual(sg.tty_safe("café ✓"), "café ✓")


if __name__ == "__main__":
    unittest.main()
