"""Link the first use of a term on a page to the Terms page, with its definition for theme/terms.js to show.

The terms and what they mean come from the Terms page itself. terms.toml says how each is found in a text.
"""
import re
import tomllib

from page import PageError, tag

TERM = re.compile(r"^(\S.*)\n: ((?:.+\n?)+)", re.M)
# What is not running text. The names of classes are those of `skylight-idl book` and of quiz.py.
SKIP = r"""
    ^(?P<fence>`{3,}).*?^(?P=fence)                             # a block of code or a diagram
  | ^\#{1,6}\ [^\n]*                                            # a heading
  | ^\|[^\n]*                                                   # a row of a table
  | (?P<tick>`+).+?(?P=tick)
  | !?\[(?:[^\[\]]|\[[^\]]*\])*\]\([^)]*\)                      # a link
  | \*\*.+?\*\*
  | <(?P<element>a|b|code|fieldset|samp|small|strong|summary)\b.*?</(?P=element)>
  | <(?P<named>p|span)\ class="(?:head|label|legend|note|pill\ plain)".*?</(?P=named)>
  | <div\ class="(?:b\ |msg\ quiz").*?</div>                    # a block of a byte strip, or a quiz
  | <span\ class="samples">.*?</div>                            # the end of the chips
  | </?[a-z][^>]*>
"""


def plain(text):
    """A definition without its Markdown."""
    return re.sub(r"[`*]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", " ".join(text.split())))


def pattern(form, capital):
    """A form also starts with a capital, at the start of a sentence. One that needs its capital is found only inside a sentence."""
    first, rest = form[0], re.escape(form[1:])
    return rf"(?<=[\w,][ ]){first}{rest}" if capital else f"[{first.lower()}{first.upper()}]{rest}"


class Terms:
    def __init__(self, page, text, rules):
        """`page` is the path of the Terms page, `text` what it says, and `rules` what terms.toml says."""
        said = {plain(name): plain(meaning) for name, meaning in TERM.findall(text)}
        if unknown := sorted(set(rules["terms"]) - set(said)):
            raise PageError(f"terms.toml names {', '.join(unknown)}, which {page} lacks")
        if missing := sorted(set(said) - set(rules["terms"])):
            raise PageError(f"{page} explains {', '.join(missing)}, which terms.toml lacks")
        self.said, self.page = said, page
        self.terms = {form.lower(): None for form in rules["not-terms"]}
        forms = {form: False for form in rules["not-terms"]}
        for name, rule in rules["terms"].items():
            if rule.get("auto", True):
                for form in [name, *rule.get("forms", [])]:
                    self.terms[form.lower()] = name
                    forms[form] = rule.get("capital", False)
        longest = sorted(forms, key=len, reverse=True)
        words = "|".join(pattern(form, forms[form]) for form in longest)
        self.find = re.compile(rf"{SKIP} | (?<![\w-])(?P<term>{words})(?![\w-])", re.M | re.S | re.X)

    def link(self, text, address):
        """The text of a page with its links. `address(place)` gives the way to a place from that page."""
        # A page that has a term in bold explains it itself.
        done = {None} | {self.terms.get(plain(bold).lower()) for bold in re.findall(r"\*\*(.+?)\*\*", text)}

        def replace(match):
            name = self.terms.get((match["term"] or "").lower())
            if name in done:
                return match[0]
            done.add(name)
            anchor = re.sub(r"[^\w-]", "", name.lower().replace(" ", "-"))
            return tag("a", match[0], "term", href=address(f"{self.page}#{anchor}"), data_term=name, data_says=self.said[name])

        return self.find.sub(replace, text)
