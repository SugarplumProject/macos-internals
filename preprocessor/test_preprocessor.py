"""Tests of the book's side: the pages that the preprocessor makes, and the match between Rust declarations and the wire."""
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

import definitions as preprocessor
import render
import rust_view
import terms

import protospec

ROOT = Path(__file__).resolve().parent.parent
OPTIONS = tomllib.loads((ROOT / "book.toml").read_text(encoding="utf-8"))["preprocessor"]["definitions"]

TERMS = (ROOT / "src" / OPTIONS["terms"]).read_text(encoding="utf-8")


def chapter(path, content):
    return {"Chapter": {"name": path, "content": content, "path": path, "sub_items": []}}


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        routines = protospec.load(ROOT / OPTIONS["definitions"]).routines
        cls.names = [name for name in routines if name != "FindWindow"]
        # One routine is on another page, and with it what has no definition yet.
        others = [name for name in protospec.load_table(ROOT / OPTIONS["table"]) if name not in routines and name != "FindWindow"]
        cls.elsewhere = "## FindWindow\n\n" + ("{{routine FindWindow}}\n\n" if "FindWindow" in routines else "")
        cls.formats = {name: f"## {protospec.words(name)}\n\n{{{{format {name}}}}}\n\n" for name in protospec.load(ROOT / OPTIONS["definitions"]).formats}
        cls.elsewhere += "".join(cls.formats.values()) + "\n".join(f"## {name}" for name in others)

    def convert(self, page=None, types="{{types}}", elsewhere=None):
        page = page if page is not None else "# Page\n\n" + "\n\n".join(
            f"## {name}\n\n{{{{routine {name}}}}}\n\n> **Our server:** answered. As `it` is [inferred]." for name in self.names
        )
        items = [chapter("ref/a.md", page), chapter("ref/types.md", types), chapter("ref/sub/b.md", elsewhere or self.elsewhere), chapter(OPTIONS["terms"], TERMS)]
        preprocessor.Book(ROOT, OPTIONS, items).run()
        return [item["Chapter"]["content"] for item in items[:3]]

    def test_a_page_gets_its_entries(self):
        page, types, _ = self.convert()
        self.assertNotIn("{{", page + types)
        self.assertEqual(re.findall(r"^## (\w+)$", page, re.M), self.names)
        self.assertEqual((page.count('<fieldset class="view">'), page.count('class="legend"')), (1, 1))
        self.assertLess(page.index("fieldset"), page.index("\n## "))
        self.assertIn('<a href="types.md#windowid">', page)
        self.assertIn('<a href="sub/b.md#findwindow">', page)
        self.assertIn('<a href="#terminatewindow">', page)
        self.assertIn("## WindowId", types)

    def index(self, not_typed="Seen. [mac]\n\n| Id | Routine |\n| --- | --- |\n| 29003 | CopySessionList |"):
        """The list of all routines, with a page about those that are not typed."""
        items = [chapter("ref/a.md", "\n\n".join(f"## {name}\n\n{{{{routine {name}}}}}" for name in self.names)), chapter("ref/types.md", "{{types}}")]
        items += [chapter("ref/sub/b.md", self.elsewhere), chapter(OPTIONS["terms"], TERMS)]
        items += [chapter("appendix/not-typed.md", not_typed), chapter("ref/all.md", "# All\n\n{{routines}}")]
        preprocessor.Book(ROOT, OPTIONS, items).run()
        return items[-1]["Chapter"]["content"]

    def test_every_routine_of_the_message_table_is_listed(self):
        page, stubs = self.index(), protospec.load_table(ROOT / OPTIONS["table"])
        documented = len(self.names) + 1
        self.assertIn(f"\n{documented} of {len(stubs)} are documented. ", page)
        self.assertEqual((page.count("<li id="), page.count("data-documented")), (len(stubs), documented))
        ids = re.findall(r'<li id="([^"]+)"', page)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(page.count('class="legend"'), 1)
        parts = re.findall(r"## (\w+)\n\n.*?samples\">(\d+) of (\d+) documented.*?(<ul>.*?</ul>)", page, re.S)
        self.assertEqual([(name, int(number)) for name, _, number, _ in parts], [
            ("CGXRendezvous", 35), ("CGXServices", 522), ("CGXWindowServer", 62), ("WSXServicesRelocated", 29),
            ("WSXServerRelocated", 8), ("CGYEventTap", 2), ("CGYSpinControl", 2),
        ])
        for name, known, number, rows in parts:
            numbers = [int(each) for each in re.findall(r'class="number">(\d+)<', rows)]
            self.assertEqual((rows.count("data-documented"), numbers), (int(known), sorted(numbers)), name)
            self.assertEqual(len(numbers), int(number))

    def test_a_routine_that_is_not_documented_says_what_the_table_says(self):
        rows = dict(re.findall(r'<li id="([^"]+)"[^>]*>(.*?)</li>', self.index()))
        self.assertIn('<a class="name" href="a.md#terminatewindow">TerminateWindow</a> <small>', rows["29205"])
        self.assertIn('<span class="name">EventPing</span> <small>24 bytes</small>', rows["29200"])
        self.assertEqual(re.findall(r'title="(\w+): ', rows["29200"]), ["binary"])
        self.assertIn("<small>48 to 16432 bytes</small>", rows["cgyeventtap-1"])
        self.assertIn("<small>68 bytes, has descriptors</small>", rows["cgyeventtap-2"])
        self.assertIn('<a class="name" href="../appendix/not-typed.md#recorded-but-not-typed">CopySessionList</a>', rows["29003"])
        self.assertEqual(re.findall(r'title="(\w+): ', rows["29003"]), ["mac", "binary"])

    def test_the_page_about_what_is_not_typed_is_checked(self):
        for said, error in (
            ("[mac]\n\n| 29205 | TerminateWindow |", "TerminateWindow has a definition"),
            ("Seen.\n\n| 29003 | CopySessionList |", "the table with CopySessionList has no mark"),
            ("[mac]\n\n| 29004 | CopySessionList |", "no CopySessionList with the id 29004"),
        ):
            with self.assertRaisesRegex(render.RenderError, f"appendix/not-typed.md: .*{error}"):
                self.index(said)

    def test_the_ports_of_the_subsystems_are_those_of_the_definitions(self):
        stubs = protospec.load_table(ROOT / OPTIONS["table"])
        for name, routine in protospec.load(ROOT / OPTIONS["definitions"]).routines.items():
            part = next(part for part in preprocessor.SUBSYSTEMS if stubs[name]["subsystem"].endswith(f"{part}_subsystem"))
            # The routines of the service port are also accepted on the session port, and some are only seen there.
            ports = {"service", "session"} if part == "CGXRendezvous" else {preprocessor.SUBSYSTEMS[part]}
            self.assertTrue(ports & set(protospec.ports_of(routine)), name)

    def test_a_routine_has_the_marks_of_how_we_know_it(self):
        definitions = protospec.load(ROOT / OPTIONS["definitions"])

        def marks(name):
            return re.findall(r'title="(\w+): ', render.routine_marks(definitions, name))

        self.assertEqual(marks("InitialEnableOfDisplayUpdates"), ["mac"])
        self.assertEqual(marks("GetNextToFrontProcess"), ["run", "binary"])
        self.assertEqual(marks("RemoveSurface"), ["binary"])
        self.assertEqual(marks("ReorderWindows"), ["mac", "inferred"])
        # A fact from our runs says nothing new about a routine that a recording has.
        self.assertNotIn("run", marks("SetProcessNotifyInterests"))
        definitions.routines["Nobody"] = {"id": 1, "request": [{"name": "it", "type": "u32", "evidence": "inferred"}]}
        with self.assertRaisesRegex(render.RenderError, "Nobody: nothing in its definition says how we know it"):
            marks("Nobody")

    def test_a_subject_can_be_a_page_elsewhere(self):
        with mock.patch.dict(OPTIONS["topics"], {"note:menu-bar": "https://example.org/bar#here"}):
            page = self.convert()[0]
        self.assertIn('<a href="https://example.org/bar#here">draws the bar</a>', page)

    def test_our_server_keeps_its_words(self):
        page = self.convert()[0]
        self.assertIn(">Our server: answered</span> As `it` is&nbsp;<span", page)
        self.assertNotIn("[inferred]", page)

    def test_tags_are_marks_on_every_page(self):
        text = "# Page\n\nSeen. [mac] Read. **[binary]** **Bold.** **[run]**\n\n| [mac] | a [public](b.md) |\n\n- [mac] `[mac]`\n\n```\n[mac]\n```\n"
        book = preprocessor.Book(ROOT, OPTIONS, [chapter(OPTIONS["terms"], TERMS)])
        page, marks = (book.convert(chapter(path, text)["Chapter"]) for path in ("appendix/a.md", "reference/reading.md"))
        mac, binary, run = (render.mark(name) for name in ("mac", "binary", "run"))
        start = f"Seen.&nbsp;{mac} Read.&nbsp;{binary} **Bold.**&nbsp;{run}\n\n| {mac} | a [public](b.md) |"
        self.assertIn(f"{start}\n\n- {mac} `[mac]`\n\n```\n[mac]\n```", page)
        self.assertRegex(page, r'\A# Page\n\n<p class="legend">.*</p>\n\nSeen')
        self.assertTrue(marks.startswith("# Page\n\nSeen"))

    def test_a_mark_has_a_word_for_everybody(self):
        for shown in re.findall(r'<span class="ev"[^>]*>', self.convert()[0]):
            self.assertRegex(shown, r'role="img" aria-label="\w+: .+" title="\w+: .+"')

    def test_a_field_has_its_types_on_lines_of_their_own_and_a_fold(self):
        page = self.convert()[0]
        self.assertIn('<b>Backing</b> <samp><a href="types.md#backingtype">BackingType</a></samp><samp>u32</samp></span>', page)
        self.assertIn('<details class="seen"><summary>Seen</summary><small>2 in 48, 5 in 32</small><small>In other recordings: 3 in 14</small></details>', page)
        self.assertNotIn("<details open", page)
        for name in ("Key offset", "Key length", "Key"):
            self.assertIn(f"<b>{name}</b>", page)

    def test_each_type_in_an_argument_is_a_link(self):
        page, types, _ = self.convert()
        self.assertIn('<b>Bounds</b> <samp><a href="types.md#rect">Rect</a>&lt;<a href="types.md#desktoppoints">DesktopPoints</a>&lt;i32&gt;&gt;</samp><samp>i32[4]</samp>', page)
        self.assertIn("<samp>Bool&lt;u8&gt;</samp>", page)
        used = types.partition("## DesktopPoints\n")[2].partition("\n## ")[0]
        self.assertIn("GetWindowShapeBounds", used)
        self.assertNotIn("SetWindowTransform", used)

    def test_a_type_without_a_size_says_what_it_depends_on(self):
        types = self.convert()[1]
        self.assertIn("each T is the type in &lt;…&gt;", types.partition("## Rect\n")[2].partition("\n## ")[0])
        self.assertIn('class="size">8 bytes<', types.partition("## ProcessSerialNumber\n")[2].partition("\n## ")[0])

    def test_a_format_has_its_parts(self):
        page = self.convert(elsewhere="{{pages}}\n\n" + self.elsewhere)[2]
        self.assertNotIn("{{", page)
        self.assertIn('<li><small>port 2</small><a href="#event-source">Event source</a></li>', page)
        location = '<samp><a href="../types.md#desktoppoints">DesktopPoints</a>&lt;f32&gt;[2] big-endian</samp><samp>f32[2] big-endian</samp>'
        self.assertIn(f"<b>Location</b> {location}", page)
        self.assertIn('<details class="msg group"><summary class="head">Mouse <span class="size">13 fields, by id</span></summary>', page)
        self.assertIn('<b class="nameless">Unknown</b> <samp>u32</samp></span><span class="means">Not known.<details class="seen">', page)
        self.assertRegex(page, r'<span class="off">55</span><span class="what"><b>Type</b> <samp><a href="[^"]*#eventtype">EventType</a></samp><samp>u32</samp>')
        self.assertIn("<i>0x1b4</i><span>Not decoded</span>", page)
        self.assertIn('aria-label="A rectangle from x 0 to 1280 and from y 0 to 24"', page)
        self.assertIn("<small>Field 53: <b>3</b></small>", page)
        self.assertEqual(page.count("<em>pub struct</em> EventRecord"), 1)

    def lists(self, page, notes=("answered.", "answered."), others=()):
        """What the lists on an appendix page become, with two routines on pages of a subject."""
        names = ("GetWindowOwner", "CreateWindow")
        first, second = (f"## {name}\n\n{{{{routine {name}}}}}\n\n> **Our server:** {note}\n" for name, note in zip(names, notes))
        subject = chapter("ref/windows.md", "# Windows\n")
        subject["Chapter"] |= {"name": "All windows", "sub_items": [chapter("ref/windows/one.md", first), chapter("ref/windows/two.md", second)]}
        rest = "\n\n".join(f"## {name}\n\n{{{{routine {name}}}}}" for name in self.names if name not in names)
        items = [subject, chapter("ref/a.md", rest), chapter("ref/types.md", "{{types}}"), chapter("ref/sub/b.md", self.elsewhere), *others]
        items += [chapter("more/lists.md", f"# Lists\n\n{page}\n"), chapter(OPTIONS["terms"], TERMS)]
        preprocessor.Book(ROOT, OPTIONS, items).run()
        return items[-2]["Chapter"]["content"]

    def test_the_notes_of_our_server_are_listed_by_their_word(self):
        issue = "[#7](https://github.com/SugarplumProject/sugarplum/issues/7)"
        page = self.lists("{{our-server recorded}}", (f"recorded. As [there](two.md#createwindow), [here](#x). [binary] {issue}.", f"recorded, once {issue}, or [so](../a.md)."))
        self.assertIn('<p class="label">All windows</p>\n\n- [GetWindowOwner](../ref/windows/one.md#getwindowowner): As [there](../ref/windows/two.md#createwindow), [here](../ref/windows/one.md#x).&nbsp;<span class="ev"', page)
        self.assertRegex(page, rf"</span> {re.escape(issue)}\n- \[CreateWindow\]\([^)]+\): once, or \[so\]\(\.\./ref/a\.md\)\. {re.escape(issue)}\n")

    def test_a_note_starts_with_a_word_that_the_book_explains(self):
        with self.assertRaisesRegex(render.RenderError, "ref/windows/two.md: the note of CreateWindow starts with `done`"):
            self.lists("", ("answered.", "done."))
        with self.assertRaisesRegex(render.RenderError, "more/lists.md: no note of our server starts with `stored`"):
            self.lists("{{our-server stored}}")
        # The note of a format, or of a part of an entry, is no status.
        elsewhere = self.elsewhere.replace("{{format Wakeup}}", "{{format Wakeup}}\n\n> **Our server:** sends one.")
        self.convert(elsewhere=elsewhere.replace("{{routine FindWindow}}", "{{routine FindWindow}}\n\n### Part\n\n> **Our server:** 0x3a is applied."))

    def test_what_is_unknown_is_listed(self):
        page = self.lists("{{unknowns}}")
        self.assertRegex(page, r'<details class="fold unknowns"><summary>All windows <span class="count">\d+</span></summary>')
        self.assertNotIn("<details open", page)
        self.assertIn('<a href="../ref/a.md#newconnectionport">NewConnectionPort</a><ul><li>Request, the field at 56 + n: ', page)
        self.assertRegex(page, r"DisplayGetRefreshTiming</a><ul><li>Reply: the fields at 36, 40 and 48\.</li>")
        self.assertIn("<li>Every event: the fields 53 and 54.</li>", page)
        self.assertRegex(page, r'<summary>Shared formats .*<a href="\.\./ref/sub/b\.md#notification">Notification</a>')
        self.assertRegex(page, r"<summary>Types .*BackingType</a><ul>.*<li>Values, <code>3</code>: ")

    def test_everything_unknown_is_counted(self):
        definitions = protospec.load(ROOT / OPTIONS["definitions"])

        def number(value):
            inner = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
            own = len(value["unknown"]) if isinstance(value, dict) and isinstance(value.get("unknown"), list) else isinstance(value, dict) and "unknown" in value
            return own + sum(number(each) for each in inner)

        counts = [int(each) for each in re.findall(r'class="count">(\d+)<', self.lists("{{unknowns}}"))]
        self.assertEqual(sum(counts), sum(number(each) for each in (definitions.routines, definitions.formats, definitions.types)))

    def test_the_book_finds_the_place_of_a_format(self):
        self.assertIn('<a href="sub/b.md#wakeup">wakeup</a>', self.convert()[0])

    def test_only_a_page_with_a_rust_view_has_the_switch(self):
        for name, number in (("Region", 0), ("Event", 1)):
            book = preprocessor.Book(ROOT, OPTIONS, [chapter("ref/b.md", self.elsewhere + "\n{{types}}"), chapter("ref/a.md", "".join(f"## {name}\n" for name in self.names)), chapter(OPTIONS["terms"], TERMS)])
            page = book.convert(chapter("ref/c.md", "# Page\n\n" + self.formats[name])["Chapter"])
            self.assertEqual((page.count("<fieldset"), page.count('class="legend"')), (number, 1))

    def test_mistakes_with_formats_are_errors(self):
        wakeup = self.formats["Wakeup"]
        for old, new, expected in (
            (wakeup, "", "no page shows Wakeup|a link to format:wakeup"),
            (wakeup, wakeup + wakeup, "Wakeup is on ref/sub/b.md already"),
            ("## Wakeup", "## Wake up", "Wakeup needs a heading `## Wakeup`"),
            (wakeup, wakeup + "## Letter\n\n{{format Letter}}\n", "no definition of Letter"),
        ):
            with self.assertRaisesRegex(render.RenderError, expected):
                self.convert(elsewhere=self.elsewhere.replace(old, new, 1))

    def test_a_message_that_is_written_by_hand_has_only_a_link(self):
        page = self.convert()[0]
        address = f"{render.RUST_DOCS}/linux/sugarplum_skylight_protocol_handshake/replies/struct.GetSessionPortReply.html"
        self.assertIn(f'<div class="rust-view"><p class="note"><a href="{address}">GetSessionPortReply</a></p></div>', page)
        self.assertNotIn("Sugarplum", re.sub(r'<a [^>]*>|title="[^"]*"', "", page))

    def test_mistakes_are_errors(self):
        for page, expected in (
            ("## CreateWindow\n\n{{routine CreateWindow}}\n", "no page shows"),
            ("## Create\n\n{{routine CreateWindow}}\n", "needs a heading"),
            ("## Nothing\n\n{{routine Nothing}}\n", "no definition of Nothing"),
            ("## CreateWindow\n\n{{routine CreateWindow}}\n\n{{routine CreateWindow}}\n", "is on ref/a.md already"),
        ):
            page += "\n".join(f"## {name}" for name in self.names if f"## {name}\n" not in page)
            with self.assertRaisesRegex(render.RenderError, expected):
                self.convert(page)
        with self.assertRaisesRegex(render.RenderError, r"a link to \w+, which no page has"):
            self.convert(types="")

    def test_no_class_is_the_name_of_a_theme(self):
        page = " ".join(self.convert())
        used = {name for names in re.findall(r'class="([^"]*)"', page) for name in names.split()}
        self.assertFalse(used & {"light", "rust", "coal", "navy", "ayu", "js", "content", "page", "header", "section"})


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
        linked = terms.Terms("terms.md", self.PAGE, self.RULES).link(text, str)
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
        linked = terms.Terms("terms.md", self.PAGE, self.RULES).link("A connection port.", "../{}".format)
        says = 'data-term="Connection port" data-says="The port of one client."'
        self.assertEqual(linked, f'A <a class="term" href="../terms.md#connection-port" {says}>connection port</a>.')

    def test_the_way_to_the_page_starts_at_each_page(self):
        items = [chapter(path, "A send right.") for path in ("a.md", "guide/b.md", "reference/windows/c.md")]
        book = [*items, chapter(OPTIONS["terms"], TERMS)]
        with self.assertRaisesRegex(render.RenderError, "no page shows"):
            preprocessor.Book(ROOT, OPTIONS, book).run()
        found = [re.search(r'href="([^"]*)"', item["Chapter"]["content"])[1] for item in items]
        self.assertEqual(found, ["terms.md#send-right", "../terms.md#send-right", "../../terms.md#send-right"])
        self.assertEqual(book[-1]["Chapter"]["content"], TERMS)

    def test_the_two_lists_have_the_same_terms(self):
        for name, expected in (("Prot", "terms.toml names Prot, which terms.md lacks"), (None, "terms.md explains Port, which terms.toml lacks")):
            rules = self.RULES["terms"] | ({name: {}} if name else {})
            if name is None:
                del rules["Port"]
            with self.assertRaisesRegex(render.RenderError, expected):
                terms.Terms("terms.md", self.PAGE, self.RULES | {"terms": rules})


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
        shown = render.quiz(self.QUIZ)
        self.assertIn('<p class="question">Is <code>a port</code> &lt;here&gt;?</p>', shown)
        self.assertIn('<li data-why="It isn&#x27;t.">Yes.</li><li data-why="See &lt;code&gt;b&lt;/code&gt;." data-right="">No.</li>', shown)
        self.assertIn("<details><summary>Show the answer</summary><p><b>No.</b> See <code>b</code>.</p></details>", shown)
        self.assertNotIn("\n", shown)

    def test_a_quiz_has_no_links(self):
        shown = render.quiz(self.QUIZ.replace("`a port`", "a port"))
        self.assertEqual(terms.Terms("terms.md", Links.PAGE, Links.RULES).link(shown, str), shown)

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
            book = [chapter("guide/a.md", f"Text.\n\n```quiz\n{source}```\n\nMore."), chapter(OPTIONS["terms"], TERMS)]
            with self.assertRaisesRegex(render.RenderError, f"guide/a.md: a quiz .*{expected}"):
                preprocessor.Book(ROOT, OPTIONS, book).run()

    def exam(self, *sources):
        """What a page with these questions of an exam becomes."""
        text = "\n\n".join(f"```exam\n{source}```" for source in sources)
        items = [chapter("guide/a.md", "# A"), chapter("guide/exam.md", text), chapter(OPTIONS["terms"], TERMS)]
        items[0]["Chapter"]["name"] = "A & b"
        book = preprocessor.Book(ROOT, OPTIONS, items)
        return book.terms.link(book.convert(book.chapters[1]), str)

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
            with self.assertRaisesRegex(render.RenderError, f"guide/exam.md: an exam question .*{expected}"):
                self.exam(source, wrong)


class RustView(unittest.TestCase):
    SOURCE = """\
wire!(newtype Field: WindowId, ColorSpaceId);
impl Words for WindowTags {
    const RUNS: &'static [Run] = u64::RUNS;
}
request! {
    /// Text.
    SetWindowListTags = 29247 -> () {
        windows: Vec<WindowId> as List<1024>,
        tags: WindowTags,
        clear: bool,
    }
}
request! {
    GetWindowColorProfile = 29453 -> GetWindowColorProfileReply {
        wid: WindowId,
    }
}
reply! {
    GetWindowColorProfileReply for GetWindowColorProfile, 40 bytes
    status body {
        color_space: ColorSpaceId,
    }
}
"""

    def view(self, text, extra=None):
        source = object.__new__(rust_view.Source)
        source.files = {"crates/skylight-protocol/window/src/lists/requests.rs": rust_view.without_comments(text)}
        return rust_view.View(source, protospec.load(ROOT / OPTIONS["definitions"]), extra or {})

    def test_the_generated_files_of_the_commit_are_read_too(self):
        # In place of the program `nix`. It does what the generator would, or fails as the commit says.
        nix = f"""#!{sys.executable}
import os, sys
from pathlib import Path
if problem := Path("crates/skylight-protocol/generate.toml").read_text():
    sys.exit(problem)
if not Path(os.environ["SUGARPLUM_HARNESS_MIG_DEFINITIONS"], "recordings.toml").is_file():
    sys.exit("other definitions")
if sys.argv[1:5] != ["develop", "path:" + os.getcwd(), "-c", "cargo"] or sys.argv[-2] != "--all":
    sys.exit(f"other arguments: {{sys.argv}}")
out = Path(sys.argv[-1], "crates/skylight-protocol/window/src/lists/requests/generated.rs")
out.parent.mkdir(parents=True)
out.write_text("pub struct Generated; // Written.\\n")
"""
        window, settings = "crates/skylight-protocol/window", "crates/skylight-protocol/generate.toml"
        texts = {f"{window}/src/lib.rs": "pub struct Mine;\n", f"{window}/tests/a.rs": "", "crates/skylight-protocol/build.rs": "", settings: "", rust_view.MANIFEST: ""}
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as programs:
            Path(programs, "nix").write_text(nix)
            Path(programs, "nix").chmod(0o755)
            self.enterContext(mock.patch.dict(os.environ, PATH=f"{programs}:{os.environ['PATH']}"))
            for name, text in texts.items():
                Path(folder, name).parent.mkdir(parents=True, exist_ok=True)
                Path(folder, name).write_text(text)
            git = ["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]

            def commit():
                for arguments in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "one"]):
                    subprocess.run([*git, *arguments], check=True)

            commit()
            # What is not committed does not count.
            Path(folder, window, "src/lib.rs").write_text("pub struct Other;\n")
            source = rust_view.Source(folder, "HEAD", ROOT / OPTIONS["definitions"])
            self.assertEqual(source.files, {f"{window}/src/lib.rs": "pub struct Mine;\n", f"{window}/src/lists/requests/generated.rs": "pub struct Generated; \n"})
            Path(folder, settings).write_text("no rule for x")
            commit()
            with self.assertRaisesRegex(rust_view.RustError, "sugarplum-skylight-protocol-generator failed: no rule for x"):
                rust_view.Source(folder, "HEAD", ROOT / OPTIONS["definitions"])
            Path(folder, rust_view.MANIFEST).unlink()
            commit()
            with self.assertRaisesRegex(rust_view.RustError, "has no crates/skylight-protocol/generator"):
                rust_view.Source(folder, "HEAD", ROOT / OPTIONS["definitions"])

    def test_fields_are_matched_in_order(self):
        message = self.view(self.SOURCE).message("SetWindowListTags")
        self.assertEqual([field["wire"] for field in message["request"]["fields"]], [["windows", "window_count"], ["tags"], ["clear"]])
        self.assertNotIn("reply", message)
        self.assertEqual(self.view(self.SOURCE).message("GetWindowColorProfile")["reply"]["fields"][0]["wire"], ["color_space"])

    def test_a_type_takes_the_words_of_its_runs(self):
        for runs, words in (
            ("u64::RUNS", 2),
            ("i32::RUNS", 1),
            ("<[T; 4]>::RUNS", 4),
            ("&[Run::one(Number::F64)]", 2),
            ("&[\n    Run::one(Number::U16),\n    Run::one(VirtualKeycode::NUMBER),\n]", 2),
            ("&[Run {\n    number: Number::U8,\n    times: 16,\n}]", 4),
            ("&[Run {\n    number: Number::F64,\n    times: 2,\n}]", 4),
            ("&[\n    Rect::<f32, Desktop>::RUNS[0],\n    DockReason::RUNS[0],\n]", 5),
        ):
            known = {"Rect": 4, "DockReason": 1}
            self.assertEqual(rust_view.words_of_runs("Type", f"const RUNS: &'static [Run] = {runs};\n", known), words, runs)
        for text in ("const WORDS: usize = 2;", "const RUNS: &'static [Run] = &[];", "const RUNS: &'static [Run] = &[Run::one(Number::U16), other()];", "const RUNS: &'static [Run] = &[Other::RUNS[0]];"):
            with self.assertRaisesRegex(rust_view.RustError, "`Type`"):
                rust_view.words_of_runs("Type", text, {})

    def test_an_item_has_its_page_in_the_documentation(self):
        window = "sugarplum_skylight_protocol_window"
        for path, kind, name, expected in (
            ("skylight-protocol/handshake/src/requests.rs", "struct", "NewConnectionPort", "linux/sugarplum_skylight_protocol_handshake/requests/struct.NewConnectionPort.html"),
            ("skylight-protocol/window/src/lists/replies.rs", "struct", "Reply", f"linux/{window}/lists/replies/struct.Reply.html"),
            ("skylight-protocol/window/src/lists/mod.rs", "type", "List", f"linux/{window}/lists/type.List.html"),
            ("skylight-protocol/meta/src/lib.rs", "enum", "Routine", "linux/sugarplum_skylight_protocol/enum.Routine.html"),
            ("models/src/window.rs", "enum", "BackingType", "linux/sugarplum_models/window/enum.BackingType.html"),
            ("mach-relay/src/relay.rs", "struct", "Relay", "macos/sugarplum_mach_relay/relay/struct.Relay.html"),
        ):
            self.assertEqual(render.rust_page(rust_view.place(f"crates/{path}", kind), name), f"https://sugarplumproject.github.io/rust/{expected}")
        request = self.view(self.SOURCE).message("SetWindowListTags")["request"]
        self.assertEqual((request["crate"], request["module"], request["kind"]), (window, "lists/requests", "struct"))

    def test_a_type_is_found_where_it_is_declared(self):
        view = self.view(self.SOURCE + "newtype! {\n    #[doc = include_str!(\"generated/WindowId.txt\")]\n    WindowId(u32)\n}\npub enum WindowTags {}\n")
        view.message("SetWindowListTags")
        self.assertEqual({name: place["kind"] for name, place in view.pages().items()}, {"WindowId": "struct", "WindowTags": "enum"})

    def test_a_format_is_matched_to_its_first_panel(self):
        source = "pub struct Record {\n    pub kind: WindowId,\n    pub sequence: u32,\n    pub payload: Vec<u8>,\n}\n"
        extra = {"codecs": {"Record": {"payload": "Rest"}}, "absent": {"Notification": ["zero"]}}
        found = self.view(self.SOURCE + source, extra).format("Notification", "Record")
        self.assertEqual([field["wire"] for field in found["fields"]], [["type"], ["sequence"], ["rest"]])
        with self.assertRaisesRegex(rust_view.RustError, "Notification: nothing stands for rest"):
            self.view(self.SOURCE + source.replace("Vec<u8>", "u32"), {}).format("Notification", "Record")

    def test_ports_come_before_the_body(self):
        source = "request! {\n    ReenableUpdateForConnectionSync = %d -> ()\n    ports {\n        coalescing: MoveSend,\n        semaphore: MoveSend,\n    }\n    body {\n        seed: u32,\n    }\n}\n"
        number = protospec.load(ROOT / OPTIONS["definitions"]).routines["ReenableUpdateForConnectionSync"]["id"]
        declared = self.view(source % number).message("ReenableUpdateForConnectionSync")["request"]["fields"]
        self.assertEqual([(field["type"], field["wire"]) for field in declared], [("PortHandle", ["coalescing"]), ("PortHandle", ["semaphore"]), ("u32", ["seed"])])

    def test_what_our_code_does_not_say_is_said_to_the_tool(self):
        name = "SetWindowListTags"
        by_hand = self.view(self.SOURCE, {"by-hand": {name: ["request"]}}).message(name)["request"]
        self.assertEqual((by_hand["by_hand"], "fields" in by_hand), (True, False))
        source = self.SOURCE.replace("        clear: bool,\n", "")
        self.assertEqual(self.view(source, {"absent": {name: {"request": ["clear"]}}}).message(name)["request"]["absent"], ["clear"])
        source = self.SOURCE.replace(name, "SetListTags")
        self.assertEqual(self.view(source, {"names": {name: "SetListTags"}}).message(name)["request"]["struct"], "SetListTags")

    def test_what_does_not_fit_is_an_error(self):
        for old, new, expected in (
            ("        clear: bool,\n", "", "nothing stands for clear"),
            ("clear: bool", "clear: u64", "does not fit"),
            ("as List<1024>", "as Lisp", "the codec Lisp"),
            ("= 29247", "= 1", "0 declarations"),
        ):
            with self.assertRaisesRegex(rust_view.RustError, expected):
                self.view(self.SOURCE.replace(old, new)).message("SetWindowListTags")


if __name__ == "__main__":
    unittest.main()
