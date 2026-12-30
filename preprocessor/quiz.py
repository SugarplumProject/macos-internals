"""Turn the questions of the guide into HTML. It has no blank line, because Markdown would end the HTML there."""
import html
import re
import tomllib

from page import PageError, escape, tag

QUIZ = re.compile(r"^```(quiz|exam)\n(.*?)^```$", re.M | re.S)


def quizzes(text, find):
    """The text of a page with its questions. `find` is that of `quiz`."""
    total = [kind for kind, _ in QUIZ.findall(text)].count("exam")
    numbers = iter(range(1, total + 1))
    return QUIZ.sub(lambda match: quiz(match[2], (next(numbers), total, find) if match[1] == "exam" else None), text)


def quiz(source, exam=None):
    """A question with its choices. quiz.js makes them buttons; without it the answer is in the closed part.

    `exam` is for a question of an exam: its number, how many there are, and a function that finds a chapter by its file
    name and gives its place in the book, its address and its title."""
    kind = "an exam question" if exam else "a quiz"
    try:
        said = tomllib.loads(source)
    except tomllib.TOMLDecodeError as error:
        raise PageError(f"{kind} is not TOML: {error}") from error
    choices = said.get("choice", [])
    if not isinstance(choices, list) or len(choices) < 2:
        raise PageError(f"{kind} needs two `[[choice]]` or more")
    for owner, keys in [(said, ["question", "chapter"] if exam else ["question"]), *((choice, ["text", "why"]) for choice in choices)]:
        for key in keys:
            if not str(owner.get(key, "")).strip():
                raise PageError(f"{kind} lacks a `{key}`")
    right = [choice for choice in choices if choice.get("correct") is True]
    if len(right) != 1:
        raise PageError(f"{kind} needs one choice with `correct = true`, not {len(right)}")

    def text(each):
        return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(each, quote=False))

    items = "".join(
        tag("li", text(choice["text"]), data_why=text(choice["why"]), **({"data_right": ""} if choice is right[0] else {})) for choice in choices
    )
    answer = tag("p", f"{tag('b', text(right[0]['text']))} {text(right[0]['why'])}")
    head, code, attributes = "Before you read on", "", {}
    if exam:
        number, total, find = exam
        place, address, title = find(said["chapter"])
        head, attributes = f"Question {number} of {total}", {"data_chapter": place}
        # The chapter is a hint, so it is with the answer until quiz.js shows it.
        answer += tag("p", f"Chapter: {tag('a', escape(title), href=address)}", "chapter")
        if "code" in said:
            if not isinstance(said["code"], str) or not said["code"].strip():
                raise PageError(f"{kind} has a `code` without text")
            # A blank line would end the block of HTML.
            code = tag("pre", tag("code", escape(said["code"].strip("\n")).replace("\n", "&#10;"), "language-text"))
    inner = tag("p", head, "head") + tag("p", text(said["question"]), "question") + code + tag("ul", items)
    return tag("div", inner + tag("details", tag("summary", "Show the answer") + answer), "msg quiz", **attributes)
