#!/usr/bin/env python3
"""The mdBook preprocessor that puts the definitions into the pages.

A page names what it wants, each on a line of its own:

    {{routine CreateWindow}}   the entry of a routine, under a heading `## CreateWindow` that the page writes itself
    {{format EventStream}}     a shared format, under a heading `## Event stream`
    {{pages}}                  which request hands out which shared page
    {{types}}                  every type, with their headings
    {{routines}}               every routine of the message table, by its id, with how we know it
    {{our-server recorded}}    the routines whose "Our server" note starts with that word, and what it says
    {{unknowns}}               everything that the definitions call unknown

A block of code with the language `quiz` becomes a question to answer. With the language `exam` it is one of the numbered
questions of a page that counts the right answers, and names the chapter to read again.

On every page, `[mac]`, `[binary]`, `[run]`, `[inferred]` and `[public]` become the marks. A page with marks also gets the
legend: under its title, or with the switch between the views before the first entry that has two. The page that explains the marks
has none. On a page with entries, an "Our server" note gets its label.

book.toml says where the definitions are, and which page explains a `flow:`, a `format:` or a `note:`. A page elsewhere has
its whole address there. A `format:` with a definition needs no entry: it is where the page has its heading.

Then the first use of each term on a page becomes a link to the Terms page. terms.py does that.
"""
import json
import posixpath
import re
import subprocess
import sys
import tomllib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skylight-protocol" / "tools"))
import protospec  # noqa: E402

import render  # noqa: E402
import terms  # noqa: E402

DIRECTIVE = re.compile(r"^\{\{(routines?|types|format|pages|our-server|unknowns)(?: +(\w+))?\}\}[ \t]*$", re.M)
HEADING = re.compile(r"^## +(\S.*?)[ \t]*$", re.M)
QUIZ = re.compile(r"^```(quiz|exam)\n(.*?)^```$", re.M | re.S)
# A tag, which may be in bold. What is in code stays as it is.
TAG = re.compile(
    r"^(?P<fence>`{3,}).*?^(?P=fence)|(?P<tick>`+)[^\n]+?(?P=tick)"
    r"|(?P<space>(?<=[^\s|>-])(?<!^\d\.) )?(?P<bold>\*\*)?\[(?P<tag>mac|binary|run|inferred|public)\](?(bold)\*\*)(?!\()",
    re.M | re.S,
)
TITLE = re.compile(r"\A# .*\n")
# The parts of the message table, in the order of the list, and the port that serves each. The last two are the client's.
SUBSYSTEMS = {
    "CGXRendezvous": "service", "CGXServices": "connection", "CGXWindowServer": "session", "WSXServicesRelocated": "connection",
    "WSXServerRelocated": "session", "CGYEventTap": None, "CGYSpinControl": None,
}
# The first word of a routine's "Our server" note. The page that explains the marks explains these too.
STATUSES = ("answered", "recorded", "stored", "provisional", "unhandled")
# That note with its first word, as long as no other heading or entry comes before it.
NOTE = re.compile(r"^\{\{routine (\w+)\}\}[ \t]*\n(?:(?!#|\{\{|> \*\*Our server:).*\n)*> \*\*Our server:\*\* (\w+)[.,:]?[ \t]*(.*)$", re.M)
ISSUE = re.compile(r"\[#\d+\]\([^)]*/issues/\d+\)")
SERVER = re.compile(r"^> \*\*Our server:\*\* (\w+)\.[ \t]*(.*)$", re.M)


def chapters(items):
    """Every chapter that has a file, the nested ones too."""
    for item in items:
        chapter = item.get("Chapter") if isinstance(item, dict) else None
        if chapter:
            if chapter.get("path"):
                yield chapter
            yield from chapters(chapter["sub_items"])


def check(definitions, table):
    """Fails unless `skylight-idl` finds nothing wrong."""
    try:
        result = subprocess.run(["skylight-idl", "check", definitions, "--table", table], capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError as error:
        raise render.RenderError("no program `skylight-idl`: use the development shell (`nix develop`)") from error
    if result.returncode:
        raise render.RenderError(result.stderr.strip())


class Book:
    def __init__(self, root, options, items):
        self.chapters = list(chapters(items))
        check(root / options["definitions"], root / options["table"])
        self.definitions = protospec.load(root / options["definitions"])
        self.topics = dict(options.get("topics", {}))
        self.stubs = protospec.load_table(root / options["table"])
        self.rust = json.loads((root / options["rust-view"]).read_text(encoding="utf-8"))
        page = options["terms"]
        said = next((chapter["content"] for chapter in self.chapters if chapter["path"] == page), "")
        self.terms = terms.Terms(page, said, tomllib.loads((root / options["term-forms"]).read_text(encoding="utf-8")))
        self.places = {}
        self.shown = {}
        for chapter in self.chapters:
            for name in HEADING.findall(chapter["content"]):
                self.places.setdefault(name, f"{chapter['path']}#{name.lower()}")
            for kind, name in DIRECTIVE.findall(chapter["content"]):
                if kind == "format":
                    topic = protospec.topic(name)
                    self.topics[topic] = f"{chapter['path']}#{topic.partition(':')[2]}"
            if re.search(r"^\{\{types\}\}", chapter["content"], re.M):
                self.places |= {name: f"{chapter['path']}#{name.lower()}" for name in self.definitions.types}

        self.notes = {}
        for chapter in self.chapters:
            for name, word, text in NOTE.findall(chapter["content"]):
                if word not in STATUSES:
                    raise render.RenderError(f"{chapter['path']}: the note of {name} starts with `{word}`, not with {', '.join(STATUSES)}")
                self.notes[name] = (word, text, chapter["path"])
        self.not_typed = self.read_not_typed()

    def by_subject(self, names):
        """The routines by subject, both in the order of the book: the title of each subject's page, and its routines. The
        pages of a subject are in the folder with the name of that page."""
        titles = {chapter["path"].removesuffix(".md"): chapter["name"] for chapter in self.chapters}
        order, subjects = list(self.places), {}
        for name in sorted(names, key=order.index):
            subjects.setdefault(posixpath.dirname(self.places[name].partition("#")[0]), []).append(name)
        return [(titles.get(folder, folder), routines) for folder, routines in subjects.items()]

    def our_server(self, page, word):
        """The notes that start with this word, in Markdown: the routine, what the note says after it, and its issues."""
        names = [name for name, note in self.notes.items() if note[0] == word]
        if not names:
            raise render.RenderError(f"{page}: no note of our server starts with `{word}`")
        out = ""
        for title, routines in self.by_subject(names):
            out += f"{render.tag('p', title, 'label')}\n\n"
            for name in routines:
                _, text, source = self.notes[name]
                issues = " ".join(ISSUE.findall(text))
                text = re.sub(rf"\s*{ISSUE.pattern}\.?", "", text)
                out += f"- [{name}]({self.link(page, name)}): {self.moved(text, source, page)} {issues}".rstrip() + "\n"
            out += "\n"
        return f'<div class="notes">\n\n{out}</div>'

    def moved(self, text, source, page):
        """The Markdown of one page as another page can have it: its links go to the same places."""

        def replace(match):
            path, sharp, anchor = match[1].partition("#")
            path = posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
            return f"]({self.address(page, path + sharp + anchor)})"

        return TAG.sub(self.mark, re.sub(r"\]\((?!\w+:)([^)]+)\)", replace, text))

    def link(self, page, target):
        place = self.places.get(target) or self.topics.get(target)
        if place is None:
            raise render.RenderError(f"{page}: a link to {target}, which no page has")
        return self.address(page, place)

    def address(self, page, place):
        if "://" in place:
            return place
        path, sharp, anchor = place.partition("#")
        path = "" if path == page and anchor else posixpath.relpath(path, posixpath.dirname(page) or ".")
        return f"{path}{sharp}{anchor}"

    def quizzes(self, page, text):
        total = [kind for kind, _ in QUIZ.findall(text)].count("exam")
        numbers = iter(range(1, total + 1))

        def find(name):
            path = posixpath.join(posixpath.dirname(page), name)
            for place, chapter in enumerate(self.chapters):
                if chapter["path"] == path:
                    return place, name, chapter["name"]
            raise render.RenderError(f"an exam question is about `{name}`, and the book has no such chapter")

        return QUIZ.sub(lambda match: render.quiz(match[2], (next(numbers), total, find) if match[1] == "exam" else None), text)

    def convert(self, chapter):
        page = chapter["path"]
        try:
            text = self.quizzes(page, chapter["content"])
        except render.RenderError as error:
            raise render.RenderError(f"{page}: {error}") from error
        renderer = render.Renderer(self.definitions, self.rust, lambda target: self.link(page, target))
        text = TAG.sub(self.mark, text)
        if DIRECTIVE.search(text):
            text = SERVER.sub(self.server, text)

        def replace(match):
            kind, name = match.groups()
            if kind == "types":
                return "\n\n".join(f"## {each}\n\n{renderer.type(each)}" for each in self.definitions.types)
            if kind == "routines":
                return self.all_routines(page, renderer)
            if kind == "pages":
                return renderer.pages()
            if kind == "our-server":
                return self.our_server(page, name)
            if kind == "unknowns":
                return renderer.unknowns(self.by_subject(self.definitions.routines))
            is_format = kind == "format"
            if name not in (self.definitions.formats if is_format else self.definitions.routines):
                raise render.RenderError(f"{page}: no definition of {name}")
            headings, wanted = HEADING.findall(match.string[: match.start()]), protospec.words(name) if is_format else name
            if not headings or headings[-1] != wanted:
                raise render.RenderError(f"{page}: {name} needs a heading `## {wanted}` right before it")
            if name in self.shown:
                raise render.RenderError(f"{page}: {name} is on {self.shown[name]} already")
            self.shown[name] = page
            return renderer.format(name) if is_format else renderer.routine(name)

        entries = [match for match in DIRECTIVE.finditer(text) if match[1] in ("routine", "format")]
        if any(match[1] == "routine" or match[2] in self.rust["formats"] for match in entries):
            first = entries[0]
            start = text.rfind("\n## ", 0, first.start()) + 1
            text = f"{text[:start]}{render.switch()}\n\n{render.legend(renderer)}\n\n{text[start:]}"
        text = DIRECTIVE.sub(replace, text)
        if 'class="ev"' in text and 'class="legend"' not in text and page != self.topics["page:marks"].partition("#")[0]:
            text = TITLE.sub(lambda match: f"{match[0]}\n{render.legend(renderer)}\n", text)
        return text

    def mark(self, match):
        if match["tag"] is None:
            return match[0]
        return ("&nbsp;" if match["space"] else "") + render.mark(match["tag"], in_text=True)

    def read_not_typed(self):
        """The routines on the page about those that are not typed, each with the mark of how we know it. The text above a
        table has the mark for all its rows."""
        page = self.topics["page:not-typed"].partition("#")[0]
        text = next((chapter["content"] for chapter in self.chapters if chapter["path"] == page), "")
        found, blocks = {}, text.split("\n\n")
        for said, table in zip(blocks, blocks[1:]):
            for number, name in re.findall(r"^\| (\d+) \| (\w+) \|", table, re.M):
                mark = re.search(r"\[(mac|run|binary)\]", said)
                if not mark:
                    raise render.RenderError(f"{page}: the text above the table with {name} has no mark")
                if name in self.definitions.routines:
                    raise render.RenderError(f"{page}: {name} has a definition, so it is typed")
                if self.stubs.get(name, {}).get("msgh_id") != number:
                    raise render.RenderError(f"{page}: the message table has no {name} with the id {number}")
                found[name] = mark[1]
        return found

    def all_routines(self, page, renderer):
        """Every routine of the message table, by subsystem and id, and the filter for them."""
        definitions = self.definitions
        only = [group for name in definitions.routines if len(samples := definitions.samples(name)) == 1 for group in samples]
        counts = [(only.count(group), group) for group, recording in definitions.recordings.items() if len(recording["files"]) == 1 and group in only]
        intro = f"{len(definitions.routines)} of {len(self.stubs)} are documented."
        if counts:
            intro += f" {sum(number for number, _ in counts)} of these are only in one of the later recordings: {render.listing([f'{number} in `{group}`' for number, group in counts])}."
        out = [intro, render.routine_legend(), render.finder()]
        for subsystem, port in SUBSYSTEMS.items():
            stubs = {name: row for name, row in self.stubs.items() if row["subsystem"].endswith(f"{subsystem}_subsystem")}
            out.append(f'<section class="routines">\n\n## {subsystem}\n\n{renderer.subsystem(subsystem, port, stubs, self.not_typed)}\n\n</section>')
        return "\n\n".join(out)

    def server(self, match):
        """An "Our server" note. The words stay, and the first ones become a label."""
        label = render.tag("span", f"Our server: {match[1]}", f"pill server {match[1]}")
        return f'<div class="our-server">\n\n{label} {match[2]}\n\n</div>'

    def run(self):
        for chapter in self.chapters:
            page, is_index = chapter["path"], "{{routines}}" in chapter["content"]
            text = self.convert(chapter)
            if page != self.terms.page and not is_index:
                text = self.terms.link(text, lambda place: self.address(page, place))
            chapter["content"] = text
        if missing := sorted((set(self.definitions.routines) | set(self.definitions.formats)) - set(self.shown)):
            raise render.RenderError(f"no page shows {', '.join(missing)}")


def main():
    if sys.argv[1:2] == ["supports"]:
        return 0 if sys.argv[2] == "html" else 1
    context, book = json.load(sys.stdin)
    try:
        options = context["config"]["preprocessor"]["definitions"]
        Book(Path(context["root"]), options, book["items"]).run()
    except (render.RenderError, protospec.DefinitionError) as error:
        print(f"definitions: {error}", file=sys.stderr)
        return 1
    json.dump(book, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
