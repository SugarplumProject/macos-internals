#!/usr/bin/env python3
"""The mdBook preprocessor for what the guide has beside its text. It runs after the one that puts the definitions into the pages.

A block of code with the language `quiz` becomes a question to answer. With the language `exam` it is one of the numbered
questions of a page that counts the right answers, and names the chapter to read again. quiz.py does that.

Then the first use of each term on a page becomes a link to the Terms page. terms.py does that.
"""
import json
import posixpath
import sys
import tomllib
from pathlib import Path

from page import PageError
from quiz import quizzes
from terms import Terms

# What the list of all routines has, and no other page. It has too many names to link in them.
ALL_ROUTINES = '<section class="routines">'


def chapters(items):
    """Every chapter that has a file, the nested ones too."""
    for item in items:
        chapter = item.get("Chapter") if isinstance(item, dict) else None
        if chapter:
            if chapter.get("path"):
                yield chapter
            yield from chapters(chapter["sub_items"])


def convert(root, options, items):
    """Changes the text of each chapter."""
    book = list(chapters(items))
    terms_page = options["terms"]
    said = next((chapter["content"] for chapter in book if chapter["path"] == terms_page), "")
    terms = Terms(terms_page, said, tomllib.loads((root / options["term-forms"]).read_text(encoding="utf-8")))

    for chapter in book:
        page = chapter["path"]
        folder = posixpath.dirname(page)

        def find(name):
            path = posixpath.join(folder, name)
            for place, other in enumerate(book):
                if other["path"] == path:
                    return place, name, other["name"]
            raise PageError(f"an exam question is about `{name}`, and the book has no such chapter")

        def address(place):
            path, sharp, anchor = place.partition("#")
            return posixpath.relpath(path, folder or ".") + sharp + anchor

        try:
            text = quizzes(chapter["content"], find)
        except PageError as error:
            raise PageError(f"{page}: {error}") from error
        if page != terms_page and ALL_ROUTINES not in text:
            text = terms.link(text, address)
        chapter["content"] = text


def main():
    if sys.argv[1:2] == ["supports"]:
        return 0 if sys.argv[2] == "html" else 1
    context, book = json.load(sys.stdin)
    try:
        convert(Path(context["root"]), context["config"]["preprocessor"]["guide"], book["items"])
    except PageError as error:
        print(f"guide: {error}", file=sys.stderr)
        return 1
    json.dump(book, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
