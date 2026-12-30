"""Tests of the part of the preprocessor for the guide: the questions, and the links to the terms."""
import re
import tomllib
import unittest
from pathlib import Path

import guide
from page import PageError
from quiz import quiz
from terms import Terms

ROOT = Path(__file__).resolve().parent.parent
OPTIONS = tomllib.loads((ROOT / "book.toml").read_text(encoding="utf-8"))["preprocessor"]["guide"]

TERMS = (ROOT / "src" / OPTIONS["terms"]).read_text(encoding="utf-8")


def chapter(path, content, name=None):
    return {"Chapter": {"name": name or path, "content": content, "path": path, "sub_items": []}}


def convert(*items):
    """The new texts of these chapters. The Terms page is behind them."""
    items = [*items, chapter(OPTIONS["terms"], TERMS)]
    guide.convert(ROOT, OPTIONS, items)
    return [item["Chapter"]["content"] for item in items]


class Links(unittest.TestCase):
    PAGE = """\
# Terms

Port
: A queue. Its **name** is a number.

Connection port
: The `port` of one [`client`](guide/a.md#client).

Connection id
: A number.

Send right
: The right to send.

Space
: A desktop.

`MIG_BAD_ID`
: An "error".
"""
    RULES = {
        "not-terms": ["send right to a semaphore"],
        "terms": {
            "Port": {},
            "Connection port": {"forms": ["connection ports"]},
            "Connection id": {"auto": False},
            "Send right": {},
            "Space": {"forms": ["Spaces"], "capital": True},
            "MIG_BAD_ID": {"auto": False},
        },
    }

    def link(self, text):
        """The text with only the links that were made, each as {the term|the words}."""
        linked = Terms("terms.md", self.PAGE, self.RULES).link(text, str)
        return re.sub(r'<a class="term"[^>]*data-term="([^"]*)"[^>]*>(.*?)</a>', r"{\1|\2}", linked)

    def test_only_the_first_use_is_linked(self):
        self.assertEqual(self.link("A port, a port.\n\nPort. Ports, ports-of."), "A {Port|port}, a port.\n\nPort. Ports, ports-of.")

    def test_the_longest_term_wins(self):
        self.assertEqual(self.link("Two connection ports, a connection id, a port."), "Two {Connection port|connection ports}, a connection id, a {Port|port}.")
        self.assertEqual(self.link("A send right to a semaphore, a send right."), "A send right to a semaphore, a {Send right|send right}.")

    def test_a_term_can_need_its_capital(self):
        self.assertEqual(self.link("Space is left. A space. Two Spaces."), "Space is left. A space. Two {Space|Spaces}.")

    def test_only_running_text_is_linked(self):
        for skipped in (
            "## The port",
            "`a port` and ``a ` port``",
            "[the port](a.md) and [`port` [mac]](a.md)",
            "```mermaid\na port\n\nport\n```",
            "| port | port |",
            '<details><summary>A <i>port</i></summary></details>',
            '<b>Port</b> <samp><a href="a.md">port</a></samp> <span title="a port">x</span>',
            '<div class="strip"><div class="b port" title="Port"><i>0</i><span>Port</span></div></div>',
        ):
            self.assertEqual(self.link(f"{skipped}\n\nA port."), f"{skipped}\n\nA {{Port|port}}.")

    def test_a_page_explains_what_it_has_in_bold(self):
        text = "A port and a send right. This is a **port**: a queue. A port."
        self.assertEqual(self.link(text), text.replace("send right", "{Send right|send right}"))

    def test_the_definition_is_in_an_attribute(self):
        linked = Terms("terms.md", self.PAGE, self.RULES).link("A connection port.", "../{}".format)
        says = 'data-term="Connection port" data-says="The port of one client."'
        self.assertEqual(linked, f'A <a class="term" href="../terms.md#connection-port" {says}>connection port</a>.')

    def test_the_way_to_the_page_starts_at_each_page(self):
        *pages, terms = convert(*(chapter(path, "A send right.") for path in ("a.md", "guide/b.md", "reference/windows/c.md")))
        found = [re.search(r'href="([^"]*)"', page)[1] for page in pages]
        self.assertEqual(found, ["terms.md#send-right", "../terms.md#send-right", "../../terms.md#send-right"])
        self.assertEqual(terms, TERMS)

    def test_the_list_of_all_routines_has_no_links(self):
        text = 'A send right.\n\n<section class="routines">\n\n## CGXServices\n\n</section>'
        self.assertEqual(convert(chapter("a.md", text))[0], text)

    def test_the_two_lists_have_the_same_terms(self):
        for name, expected in (("Prot", "terms.toml names Prot, which terms.md lacks"), (None, "terms.md explains Port, which terms.toml lacks")):
            rules = self.RULES["terms"] | ({name: {}} if name else {})
            if name is None:
                del rules["Port"]
            with self.assertRaisesRegex(PageError, expected):
                Terms("terms.md", self.PAGE, self.RULES | {"terms": rules})


class Quizzes(unittest.TestCase):
    QUIZ = """\
question = "Is `a port` <here>?"

[[choice]]
text = "Yes."
why = "It isn't."

[[choice]]
text = "No."
correct = true
why = "See `b`."
"""

    def test_a_quiz_is_a_box(self):
        shown = quiz(self.QUIZ)
        self.assertIn('<p class="question">Is <code>a port</code> &lt;here&gt;?</p>', shown)
        self.assertIn('<li data-why="It isn&#x27;t.">Yes.</li><li data-why="See &lt;code&gt;b&lt;/code&gt;." data-right="">No.</li>', shown)
        self.assertIn("<details><summary>Show the answer</summary><p><b>No.</b> See <code>b</code>.</p></details>", shown)
        self.assertNotIn("\n", shown)

    def test_a_quiz_has_no_links(self):
        shown = quiz(self.QUIZ.replace("`a port`", "a port"))
        self.assertEqual(Terms("terms.md", Links.PAGE, Links.RULES).link(shown, str), shown)

    def test_mistakes_are_errors_with_the_page(self):
        first, second = self.QUIZ.index("[[choice]]"), self.QUIZ.rindex("[[choice]]")
        for source, expected in (
            (self.QUIZ[:second], "two `\\[\\[choice"),
            (self.QUIZ.replace("correct = true\n", ""), "not 0"),
            (self.QUIZ.replace("text =", "correct = true\ntext =", 1), "not 2"),
            (self.QUIZ[first:], "lacks a `question`"),
            (self.QUIZ.replace("Yes.", " "), "lacks a `text`"),
            (self.QUIZ.replace('why = "It isn\'t."\n', ""), "lacks a `why`"),
            ("question\n", "not TOML"),
        ):
            with self.assertRaisesRegex(PageError, f"guide/a.md: a quiz .*{expected}"):
                convert(chapter("guide/a.md", f"Text.\n\n```quiz\n{source}```\n\nMore."))

    def exam(self, *sources):
        """What a page with these questions of an exam becomes."""
        text = "\n\n".join(f"```exam\n{source}```" for source in sources)
        return convert(chapter("guide/a.md", "# A", "A & b"), chapter("guide/exam.md", text))[1]

    def test_the_questions_of_an_exam_are_numbered(self):
        source = 'chapter = "a.md"\n' + self.QUIZ
        page = self.exam(source, 'code = """\n01 <02>\n\n  03\n"""\n' + source.replace("`a port`", "a port"))
        first, second = page.split("\n\n")
        self.assertTrue(first.startswith('<div class="msg quiz" data-chapter="0"><p class="head">Question 1 of 2</p>'))
        self.assertIn('<p class="head">Question 2 of 2</p>', second)
        self.assertNotIn("<pre>", first)
        self.assertIn('?</p><pre><code class="language-text">01 &lt;02&gt;&#10;&#10;  03</code></pre><ul>', second)
        # The chapter is a hint, so it is only in the closed answer.
        self.assertIn('See <code>b</code>.</p><p class="chapter">Chapter: <a href="a.md">A &amp; b</a></p></details></div>', first)
        self.assertEqual(page.count("A &amp; b"), 2)
        self.assertNotIn('class="term"', page)

    def test_mistakes_in_an_exam_are_errors_with_the_page(self):
        source = 'chapter = "a.md"\n' + self.QUIZ
        for wrong, expected in (
            (self.QUIZ, "lacks a `chapter`"),
            (source.replace("a.md", "b.md"), "is about `b.md`, and the book has no such chapter"),
            (source.replace("correct = true\n", ""), "not 0"),
            ('code = " "\n' + source, "has a `code` without text"),
            ("chapter =\n", "is not TOML"),
        ):
            with self.assertRaisesRegex(PageError, f"guide/exam.md: an exam question .*{expected}"):
                self.exam(source, wrong)


if __name__ == "__main__":
    unittest.main()
