"""Turn definitions into HTML: the entry of a routine, and the types.

The HTML has no blank line, because Markdown would end the HTML there. It uses `<samp>` for bytes and Rust code, since mdBook
puts its own style on every `<code>`.
"""
import html
import re
import tomllib

import protospec

# The mark, the word and what it means. The words are those of the definitions, and of `[mac]` in the pages.
MARKS = {
    "mac": ("🍎", "seen on real macOS"),
    "binary": ("🔍", "read from Apple's binary"),
    "run": ("🧪", "seen in our runs"),
    "inferred": ("💭", "our conclusion, not checked"),
    "public": ("📖", "from Apple's public headers"),
}
# What they say of a routine as a whole, in the list of all routines.
ROUTINE_MARKS = {
    "mac": "in a recording",
    "run": "seen in our runs, but in no recording",
    "binary": "its message was read, at least in part, from Apple's binary",
    "inferred": "what it does is a guess",
}
# The documentation of our Rust code. It has a part for each platform, with the crates that build there.
RUST_DOCS = "https://sugarplumproject.github.io/rust"
MACOS_CRATES = {"sugarplum_layer_readback", "sugarplum_mach_relay", "sugarplum_sys"}
# How a format gets from one side to the other.
DIRECTIONS = {"server": "server → client", "client": "client → server", "both": "both directions"}
# The words at the ends of a region.
LIMITS = {-(2**31): "INT_MIN", 2**31 - 1: "INT_MAX"}
# The recordings that a count means when it names none.
MAIN = "paired"
FIXED = {"header": "Header", "descriptors": "Count", "ndr": "NDR", "status": "Status"}


class RenderError(Exception):
    """A definition that cannot be shown, such as one with a link to a routine that no page has."""


def escape(text):
    return html.escape(str(text), quote=True)


def tag(name, inner, css="", **attributes):
    attributes = {"class": css} | attributes if css else attributes
    return f"<{name}" + "".join(f' {key.replace("_", "-")}="{escape(value)}"' for key, value in attributes.items()) + f">{inner}</{name}>"


def mark(evidence, in_text=False, meaning=None):
    """The evidence mark. In running text an inferred fact also says so in a word. A `&nbsp;` before the mark keeps it
    on the line of the text."""
    symbol, usual = MARKS[evidence]
    meaning = meaning or usual
    shown = tag("span", symbol, "ev", role="img", aria_label=f"{evidence}: {meaning}", title=f"{evidence}: {meaning}")
    return shown + ("&nbsp;inferred" if in_text and evidence == "inferred" else "")


def human(name):
    """The name of a field for a reader: `shape_size` is "Shape size"."""
    return name.replace("_", " ").capitalize()


def rust_page(place, name):
    """The address of an item in the Rust documentation, from what rust-view.json says of it."""
    part = "macos" if place["crate"] in MACOS_CRATES else "linux"
    return "/".join(each for each in (RUST_DOCS, part, place["crate"], place["module"], f"{place['kind']}.{name}.html") if each)


def count(number, one, many=None):
    return f"{number} {one if number == 1 else many or one + 's'}"


def listing(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def upper_first(text):
    return text[:1].upper() + text[1:]


class Renderer:
    def __init__(self, definitions, rust, link):
        """`link(target)` gives the address of a `[Name]`, a `flow:` or a `format:`."""
        self.definitions, self.rust, self.link = definitions, rust, link

    # --- Text ---

    def text(self, text, fields=()):
        """A text of a definition. The name of a field stands there as it does in the panels."""
        out = ""
        for kind, *rest in protospec.tokens(text):
            if kind == "text":
                out += escape(rest[0])
            elif kind == "code":
                out += tag("b", human(rest[0])) if rest[0] in fields else tag("code", escape(rest[0]))
            elif kind == "name":
                out += tag("a", escape(rest[0]), href=self.link(rest[0]))
            else:
                out += tag("a", escape(rest[0]), href=self.link(rest[1]))
        return out

    def fact(self, fact, fields=(), key="text"):
        return f"{self.text(fact[key], fields)}&nbsp;{mark(fact['evidence'], in_text=True)}"

    def fold(self, title, items):
        """A closed list with its length."""
        if not items:
            return ""
        inner = tag("ul", "".join(tag("li", item) for item in items))
        return tag("details", tag("summary", f'{title} {tag("span", len(items), "count")}') + inner, "fold")

    def requirements(self, owner, rules, fields=()):
        if not rules:
            return ""
        items = []
        for rule in rules:
            name = f"{owner.lower()}-{rule['id']}"
            text = f"A {rule['who']} {tag('strong', rule['level'])} {self.text(rule['text'], fields)}. "
            text += f"{self.text(rule['why'], fields)}&nbsp;{mark(rule['evidence'], in_text=True)} "
            text += tag("a", "#", "anchor", href=f"#{name}", aria_label="Link to this requirement")
            items.append(tag("li", text, id=name))
        return tag("div", tag("p", "Requirements", "label") + tag("ul", "".join(items)), "rules")

    # --- What was seen ---

    def pairs(self, field, pairs):
        return ", ".join(f"{self.value(field, value)} in {number}" for value, number in pairs)

    def value(self, field, value):
        return escape(protospec.show(value, protospec.is_hex(self.definitions, field)))

    def seen(self, routine, way, part):
        """The values that were recorded: those of the main recordings, and what the others add to them."""
        seen = self.definitions.seen(routine, way, part.name)
        if not seen:
            return []
        main = MAIN if MAIN in seen else next(iter(seen))
        total, first = self.definitions.answered(routine, way)[main], seen[main]
        if "distinct" in first:
            return [f"{first['distinct']} different values in {total}"]
        values, missing = first["values"], first.get("not_saved", 0)
        if len(values) == 1 and not missing:
            lines = [f"{self.value(part.field, values[0][0])} in {'all ' if total > 1 else ''}{total}"]
        else:
            lines = [", ".join(each for each in (self.pairs(part.field, values), f"not saved in {missing}" if missing else "") if each)]
        known, more = {str(value) for value, _ in values}, {}
        for group in seen:
            for value, number in seen[group].get("values", []):
                if str(value) not in known:
                    more[str(value)] = (value, more.get(str(value), (value, 0))[1] + number)
        added = [self.pairs(part.field, sorted(more.values(), key=lambda each: -each[1]))] if more else []
        added += ["many different values" for each in seen.values() if "distinct" in each][:1]
        return lines + (["In other recordings: " + ", ".join(added)] if added else [])

    def aside(self, routine, way, part, names):
        """What a reader does not need to read the field: the values seen, and a note. It is closed, and quiet."""
        seen = self.seen(routine, way, part)
        lines = seen + ([self.text(part.field["note"], names)] if "note" in part.field else [])
        if not lines:
            return ""
        return tag("details", tag("summary", "Seen" if seen else "Notes") + "".join(tag("small", line) for line in lines), "seen")

    def samples(self, routine):
        samples = self.definitions.samples(routine)
        if not samples:
            return "no samples" if self.definitions.counted(routine) else "not counted yet"
        if MAIN not in samples:
            return ", ".join(f"{count(number, 'sample')} in {tag('i', group)}" for group, number in samples.items())
        first = count(samples.pop(MAIN), "sample")
        if not samples:
            return first
        details = ", ".join(f"{number} in {group}" for group, number in samples.items())
        return first + ", " + tag("span", f"{sum(samples.values())} more in other recordings", title=details)

    # --- Messages ---

    def css_kind(self, part):
        if part.role in ("port", "memory"):
            return {"port": "port", "memory": "mem"}[part.role]
        if part.role == "gap":
            return "gap"
        if part.field is None and part.role == "key":
            return "unk"
        if part.role in FIXED or part.role == "padding":
            return "pad" if part.role == "padding" else "fix"
        if "ignored" in part.field:
            return "fix"
        return "unk" if "unknown" in part.field else "num"

    def label(self, part):
        if part.role in FIXED:
            return FIXED[part.role]
        if part.role == "padding":
            return ""
        if part.field is None or "name" in part.field:
            return human(part.name)
        # An event's field has a number, which tells more.
        return f"Field {part.at}" if part.role == "key" else "Unknown"

    def strip(self, message, offset=protospec.Part.offset, unit="byte"):
        """The parts side by side. A large one is not drawn to scale."""
        blocks = ""
        for part in message.parts:
            size = "length varies" if part.size is None else count(part.size, unit)
            name = self.label(part)
            blocks += tag(
                "div",
                tag("i", offset(part)) + tag("span", name or "&nbsp;"),
                f"b {self.css_kind(part)}",
                style=f"flex-grow:{min(part.size or 24, 48)}",
                title=f"{name or 'Padding, not initialized'}, {size} at {offset(part)}",
            )
        return tag("div", blocks, "strip", aria_hidden="true")

    def type_of(self, field):
        """The field's type and, on a line of its own, what a named type is on the wire."""
        name = field["type"]
        many = "[]" if field.get("list") else f"[{field['times']}]" if "times" in field else ""
        many += " big-endian" if field.get("big_endian") else ""
        if name not in self.definitions.types:
            shown = {"str": "string"}.get(name, name) + many
            return tag("samp", shown) + (tag("samp", "memory") if field.get("in") == "memory" else "")
        inner = tag("samp", tag("a", name + many, href=self.link(name)))
        if field.get("in") == "memory":
            return inner + tag("samp", "memory")
        if protospec.is_bytes(field, self.definitions.types):
            return inner + tag("samp", "bytes")
        return inner + tag("samp", protospec.on_wire(name, self.definitions.types) + many)

    def rows(self, routine, way, message, names):
        rows = ""
        for part in message.fields():
            field = part.field
            key = next((key for key in ("meaning", "unknown", "ignored") if key in field), None)
            name = tag("b", self.label(part)) if "name" in field else tag("b", "Unknown", "nameless")
            text = self.text(field.get(key, ""), names)
            if key == "unknown":
                text = f"Not known. {text}".rstrip()
            if "right" in field:
                # What the server gets is a right that has arrived, whatever the client sent it with.
                text = f"{text} {'Arrives as' if way == 'request' else 'Sent with'} {tag('code', field['right'])}.".lstrip()
            rows += tag(
                "li",
                tag("span", part.offset(), "off")
                + tag("span", name + " " + self.type_of(field), "what")
                + tag("span", text + self.aside(routine, way, part, names), "means")
                + (mark(field["evidence"]) if "evidence" in field else tag("span", "")),
                self.css_kind(part),
            )
        letters = {}
        for part in message.parts:
            for (counted, _, padded), letter in zip(part.after, protospec.LETTERS):
                letters[letter] = f"{tag('i', letter)} is {tag('b', human(counted))}" + (", rounded up to a multiple of 4" if padded else "")
        return tag("ul", rows, "wire") + (tag("p", listing(list(letters.values())) + ".", "wire note") if letters else "")

    def panel(self, routine, way):
        message = protospec.layout(self.definitions, routine, way)
        if message is None:
            return ""
        size = f"{message.least} bytes" if message.least == message.most else f"{message.least} to {message.most} bytes"
        if sizes := self.definitions.sizes(routine, way):
            size += f" ({listing([str(each) for each in sizes]) if len(sizes) < 4 else f'{min(sizes)} to {max(sizes)}'} recorded)"
        arrow = {"request": "→", "reply": "←"}[way]
        inner = ""
        if message.fields():
            names = {part.name for each in ("request", "reply") for part in self.fields(routine, each)}
            inner = self.strip(message) + self.rows(routine, way, message, names)
        else:
            size = ("no arguments · " if way == "request" else "status only · ") + size
        inner += self.declaration(self.rust["messages"].get(routine, {}).get(way), routine, message) + self.examples(routine, way, message)
        head = tag("span", arrow, "dir", aria_hidden="true") + f" {way.title()} " + tag("span", size, "size")
        return tag("section", tag("p", head, "head") + inner, f"msg {way}")

    def fields(self, routine, way):
        message = protospec.layout(self.definitions, routine, way)
        return message.fields() if message else []

    # --- Rust ---

    def rust_type(self, kind):
        """A Rust type, with a link to each of ours that is in it."""
        pages = self.rust["pages"]
        pieces = re.split(r"(\w+)", kind)
        return "".join(tag("a", each, href=rust_page(pages[each], each)) if each in pages else escape(each) for each in pieces)

    def declaration(self, rust, name, message):
        """Our code's declaration, each field at the offset of what it stands for. `name` is what has the message. A message
        that the code writes by hand from a struct of another shape has only the link to that."""
        if rust is None:
            return ""
        source = ""
        if "crate" in rust:
            called = rust["struct"].partition("<")[0]
            source = tag("p", tag("a", escape(called), href=rust_page(rust, called)), "note")
        if rust.get("by_hand"):
            return tag("div", source, "rust-view")
        parts = {part.name: part for part in message.fields()}
        status = {part.name: part for part in message.parts if part.role == "status"}
        lines = ""
        for field in rust["fields"]:
            part = parts.get(field["wire"][0]) or status.get(field["wire"][0])
            if part is None:
                raise RenderError(f"{name}: rust-view.json knows a field `{field['wire'][0]}`; run `just rust-view`")
            says, start = self.label(part), field.get("bytes", [0])[0]
            notes = []
            if "bytes" in field:
                notes.append(f"bytes {field['bytes'][0]} to {field['bytes'][1] - 1} of {says}, {part.field['type']} on the wire")
            elif len(field["wire"]) == 1 and field["name"] != part.name:
                notes.append(says if "name" in part.field else "not known")
            if note := self.rust["types"].get(field["type"], {}).get("note"):
                notes.append(note)
            comment = tag("s", "// " + escape("; ".join(notes))) if notes else ""
            code = f"{field['name']}: " if field["name"] else ""
            code = tag("span", f"{'' if not code or '<' in rust['struct'] else '<em>pub</em> '}{code}{tag('u', self.rust_type(field['type']))}{',' if code else ''} {comment}")
            offset = str(part.at + start) if start else part.offset()
            lines += tag("span", tag("span", offset, "off") + code, f"ln f {self.css_kind(part)}")
            for other in field["wire"][1:]:
                extra = parts[other]
                comment = tag("s", f"// {self.label(extra)}: from {field['name']}")
                lines += tag("span", tag("span", extra.offset(), "off") + tag("span", comment), f"ln f {self.css_kind(extra)}")
        absent = rust.get("absent", [])
        for part in (parts[name] for name in absent):
            comment = tag("s", f"// {self.label(part)}: not a field of our struct")
            lines += tag("span", tag("span", part.offset(), "off") + tag("span", comment), f"ln f {self.css_kind(part)}")
        left_out = set(parts) - set(absent) - {name for field in rust["fields"] for name in field["wire"]}
        if left_out:
            raise RenderError(f"{name}: rust-view.json lacks `{sorted(left_out)[0]}`; run `just rust-view`")
        struct = escape(rust["struct"])
        if struct == "()":
            lines = tag("span", tag("u", struct), "ln")
        elif struct != "bool":
            start = struct if "<" in rust["struct"] else f"<em>pub struct</em> {struct}"
            lines = tag("span", start + (" {" if lines else ";"), "ln") + lines + (tag("span", "}", "ln") if lines else "")
        return tag("div", tag("samp", lines, "code" if message.least == message.most else "code varies") + source, "rust-view")

    def literal(self, kind, value, in_hex):
        """A value of a Rust type, as one would write it. The value of a structure is a table of its fields."""
        known = self.rust["types"].get(kind) or self.rust["types"].get(kind.partition("<")[0], {})
        if isinstance(value, dict):
            shown = {name: protospec.show(each, in_hex) for name, each in value.items()}
            if kind.startswith("["):
                return f"[{', '.join(shown.values())}]"
            template = known.get("literal", kind + " { " + ", ".join(f"{name}: {{{name}}}" for name in shown) + " }")
            shown |= {str(place): each for place, each in enumerate(shown.values())}  # or by place, for any names
            return re.sub(r"\{(\w+)\}", lambda match: shown.get(match[1], match[0]), template)
        text, template = protospec.show(value, in_hex), known.get("literal", "{}")
        if isinstance(template, dict):
            template = template.get(text, template["other"])
        return template.replace("{}", text)

    def rust_value(self, field, pieces):
        found = [pieces[name] for name in field["wire"]]
        piece = found[0]
        if piece.part.role == "status":
            return f"{field['type']}({piece.value})"
        kind, in_hex = field["type"], protospec.is_hex(self.definitions, piece.part.field)
        if "bytes" in field:
            return f"{protospec.word(piece.data, field['bytes'][0]):#x}"
        if piece.value is None and piece.part.role in ("memory", "bytes"):
            return f"/* {count(protospec.word(piece.data, 12), 'byte') if piece.part.role == 'memory' else 'the bytes'} */"
        inner = re.fullmatch(r"Vec<(\w+)>|\[(.+); \d+\]", kind)
        structure = self.definitions.types.get(piece.part.field["type"], {}).get("field")
        if structure and piece.value is not None and not piece.part.field.get("list"):
            names = [each.get("name", f"at_{number}") for number, each in enumerate(structure)]
            return self.literal(kind, dict(zip(names, piece.value)), in_hex)
        if isinstance(piece.value, list):
            start, item = ("vec![", inner[1]) if inner and inner[1] else ("[", inner[2]) if inner else ("/* ", "")
            return start + ", ".join(self.literal(item, value, in_hex) for value in piece.value) + (" */" if start == "/* " else "]")
        if len(found) > 1 and all(each.part.role == "number" for each in found):
            return self.literal(kind, {each.part.name: each.value for each in found}, in_hex)
        text = self.literal(kind, piece.value, in_hex)
        return f"[{text}]" if inner and not text.startswith("[") else text

    # --- Examples ---

    def examples(self, routine, way, message):
        shown = []
        for vector in self.definitions.vectors.get(routine, []):
            if way not in vector:
                continue
            read = protospec.read_vector(self.definitions, routine, vector)
            pieces, memory = (read.request, read.memory) if way == "request" else (read.reply, read.reply_memory)
            shown.append(self.example(routine, way, vector, pieces, memory))
        if not shown:
            return ""
        title = "Example" if len(shown) == 1 else f"{len(shown)} examples"
        return tag("details", tag("summary", title) + "".join(shown), "ex")

    def example(self, routine, way, vector, pieces, memory):
        memory, is_cut = iter(memory), False
        blocks = below = ""
        for piece in pieces:
            part, says = piece.part, ""
            if part.role == "header":
                says = f"id {protospec.word(piece.data, 20)}"
            elif part.role == "descriptors":
                says = str(protospec.word(piece.data, 0))
            elif part.role == "memory":
                data, size = next(memory), protospec.word(piece.data, 12)
                says = f"{size} bytes, below" if size else "0 bytes"
                meaning = f": {tag('b', self.value(part.field, piece.value))}" if piece.value is not None else ""
                if len(data) < size:
                    is_cut, meaning = True, f": the first {len(data)} of {size} bytes"
                if size:
                    below += tag("div", tag("samp", data.hex(" ")) + tag("small", self.label(part) + meaning), "x mem wide")
            elif part.role == "status":
                says = str(piece.value)
            elif part.role in ("number", "text", "list", "bytes") and piece.value is not None:
                says = self.value(part.field, piece.value)
            name = self.label(part) or "Padding"
            says = f": {tag('b', says)}" if says else ""
            blocks += tag("div", tag("samp", piece.data.hex(" ")) + tag("small", name + says), f"x {self.css_kind(part)}")
        origin = "Recorded on Big Sur" if vector["from"] == "recorded" else "Made up, not recorded"
        caption = f"{upper_first(self.text(vector['title']))}. {origin}, with port names and addresses set to 0."
        if is_cut:
            caption += " The memory is cut short."
        if "status" in vector:
            caption += f" The server answered with status {vector['status']}."
        if vector.get("no_reply"):
            caption += " The recording lacks the reply."
        code = ""
        rust = self.rust["messages"].get(routine, {}).get(way)
        if rust and not rust.get("by_hand"):
            by_name = {piece.part.name: piece for piece in pieces if piece.part.role != "padding"}
            values = [(field["name"], escape(self.rust_value(field, by_name))) for field in rust["fields"]]
            if rust["struct"] in ("bool", "()"):
                lines = tag("span", tag("u", values[0][1] if values else "()"), "ln")
            else:
                start = escape(rust["struct"].partition("<")[0])
                lines = tag("span", start + (" {" if values else ""), "ln")
                lines += "".join(tag("span", f"{name}: {tag('u', value)},", "ln in") for name, value in values)
                lines += tag("span", "}", "ln") if values else ""
            code = tag("div", tag("samp", lines, "code"), "rust-view")
        return tag("p", caption, "note") + tag("div", blocks + below, "wire dump") + code

    # --- Whole entries ---

    def routine(self, name):
        definition = self.definitions.routines[name]
        names = {part.name for way in ("request", "reply") for part in self.fields(name, way)}
        chips = tag("code", definition["id"]) + "".join(tag("span", f"{port} port", f"pill {port}") for port in protospec.ports_of(definition))
        if definition.get("one_way"):
            chips += tag("span", "one-way, no reply", "pill plain")
            if "one_way_evidence" in definition:
                chips += mark(definition["one_way_evidence"])
        chips += tag("span", self.samples(name), "samples")
        summary = self.text(definition["summary"], names)
        if "summary_evidence" in definition:
            summary += "&nbsp;" + mark(definition["summary_evidence"], in_text=True)

        out = [tag("div", chips, "chips"), tag("p", summary)]
        out += [self.panel(name, way) for way in ("request", "reply")]
        out.append(self.errors(name, definition, names))
        out.append(self.requirements(name, definition.get("rule", []), names))
        out.append(self.fold("What Big Sur does", [self.fact(fact, names) for fact in definition.get("fact", [])]))
        out.append(self.fold("Not known", [self.text(each["text"], names) for each in definition.get("unknown", [])]))
        return self.block(out)

    # --- Shared formats ---

    def format(self, name):
        definition = self.definitions.formats[name]
        kind, panels = definition["kind"], definition.get("panel", [])
        fields = {field["name"] for panel in panels for field in panel["field"] if "name" in field}
        layouts = [protospec.panel_layout(self.definitions, panel, definition.get("size")) for panel in panels]
        calls = sum("routine" in step for part in definition.get("part", []) for step in part["step"])
        says = {"sequence": count(calls, "call"), "memory": f"{definition.get('size', 0):#x} bytes"}.get(kind)
        if says is None:
            same = {layout.most for layout in layouts if layout.parts[0].role not in ("key", "bits")}
            says = f"{same.pop()} bytes" if len(same) == 1 and None not in same else "length varies"
        chips = tag("span", kind, "pill plain") + tag("span", DIRECTIONS[definition["sent_by"]], "pill plain") + tag("span", says, "samples")
        out = [tag("div", chips, "chips")]
        if "summary" in definition:
            mark_of = {"evidence": definition["summary_evidence"]} if "summary_evidence" in definition else None
            text = self.fact(definition | mark_of, fields, "summary") if mark_of else self.text(definition["summary"], fields)
            out.append(tag("p", text))
        if kind == "memory":
            out.append(self.page(definition))
        out += [self.format_panel(name, panel, layout, fields, kind == "memory") for panel, layout in zip(panels, layouts)]
        if kind == "memory" and not panels:
            out.append(tag("p", "Nothing on this page is decoded."))
        if kind == "sequence":
            out.append(self.steps(definition["part"]))
        out += self.format_examples(name)
        out.append(self.requirements(name, definition.get("rule", []), fields))
        out.append(self.fold("What Big Sur does", [self.fact(fact, fields) for fact in definition.get("fact", [])]))
        out.append(self.fold("Not known", [self.text(each["text"], fields) for each in definition.get("unknown", [])]))
        return self.block(out)

    def steps(self, parts):
        """The steps of a sequence, by part. Their numbers go on from one part to the next."""
        inner, number, has_session = "", 1, False
        for part in parts:
            items = ""
            for step in part["step"]:
                routine = step.get("routine")
                if routine:
                    # A name can break before each of its words.
                    name = tag("a", tag("samp", re.sub(r"(?<=[a-z])(?=[A-Z])", "<wbr>", routine)), href=self.link(routine))
                    ports = protospec.ports_of(self.definitions.routines[routine])
                    if has_session and "session" in ports:
                        # A routine that the service port has too: the client uses the port it was given.
                        ports = ["session"]
                    has_session = has_session or routine == "GetSessionPort"
                else:
                    name, ports = tag("b", self.text(step["title"])), []
                head = name + (tag("small", escape(step["only"])) if "only" in step else "")
                head = tag("span", head) + "".join(tag("span", f"{port} port", f"pill {port}") for port in ports)
                items += tag("li", tag("div", head, "step") + tag("p", self.fact(step)), "" if routine else "silent")
            title = tag("p", escape(part["title"]), "label")
            inner += tag("section", title + tag("ol", items, start=number), "stage loop" if part.get("repeats") else "stage")
            number += len(part["step"])
        return tag("div", inner, "steps")

    def handed_out(self, definition):
        """The routine whose reply has a shared page, and which of its ports that is, if it has several."""
        routine, _, name = definition["from"].partition(".")
        ports = [field["name"] for field in self.definitions.routines[routine]["reply"] if field.get("in") == "port"]
        return routine, f"port {ports.index(name) + 1}" if len(ports) > 1 else ""

    def page(self, definition):
        """Where a shared page comes from, and how large it is."""
        routine, port = self.handed_out(definition)
        lines = [
            ("From", self.text(f"[{routine}]") + (f", {port}" if port else "")),
            ("Size we make", f"{definition['size']:#x}" + (", our choice" if definition.get("size_chosen") else "")),
            ("Bytes the client maps", f"{definition['mapped']:#x}" if "mapped" in definition else None),
            ("Client access", definition.get("access")),
        ]
        known = f"&nbsp;{mark(definition['evidence'])}"
        said = "".join(tag("dt", label) + tag("dd", text + ("" if text.endswith("our choice") else known) if text else "unknown") for label, text in lines)
        return tag("dl", said, "life")

    def pages(self):
        """Which request hands out which shared page."""
        rows = {}
        for name, definition in self.definitions.formats.items():
            if definition["kind"] == "memory":
                routine, port = self.handed_out(definition)
                link = tag("a", escape(protospec.words(name)), href=self.link(protospec.topic(name)))
                rows.setdefault(routine, []).append((port, link))
        inner = ""
        for routine, pages in sorted(rows.items(), key=lambda row: -len(row[1])):
            ports = protospec.ports_of(self.definitions.routines[routine])
            what = self.text(f"[{routine}]") + "".join(tag("span", f"{port} port", f"pill {port}") for port in ports)
            given = (tag("li", (tag("small", port) if port else "") + link) for port, link in sorted(pages))
            inner += tag("li", tag("span", what) + tag("ul", "".join(given)))
        return self.block([tag("ul", inner, "handout")])

    def format_panel(self, name, panel, layout, names, in_hex):
        """One layout of a format. Its rows have an offset, or the number of an event's field, or the bits of a word."""
        role = layout.parts[0].role

        def place(part):
            if part.role == "bits":
                first, last = part.field["bits"]
                return f"{first}–{last}"
            return f"{part.at:#x}" if in_hex else part.offset()

        rows = ""
        for part in layout.fields():
            field = part.field
            text = self.text(field.get("meaning", ""), names) or (f"Not known. {self.text(field['unknown'], names)}".rstrip() if "unknown" in field else "")
            if "events" in field:
                text += tag("small", f"In: {escape(field['events'])}")
            cases = "".join(tag("li", tag("code", each["value"]) + tag("span", self.fact(each, names, "meaning"))) for each in field.get("value", []))
            text += tag("ul", cases, "cases") if cases else ""
            more = [tag("details", tag("summary", title) + tag("small", self.text(field[key], names)), "seen") for key, title in (("seen", "Seen"), ("note", "Notes")) if key in field]
            what = tag("samp", "repeated") if "repeats" in field else tag("samp", count(part.size, "bit")) if part.role == "bits" else self.type_of(field)
            label = tag("b", self.label(part)) if "name" in field else tag("b", "Unknown", "nameless")
            # The marks of the cases are enough.
            shown = tag("span", "") if cases else mark(field["evidence"])
            inner = tag("span", place(part), "off") + tag("span", f"{label} {what}", "what") + tag("span", text + "".join(more), "means") + shown
            rows += tag("li", inner, self.css_kind(part))
        if role == "key":
            size = count(len(layout.parts), "field") + ", by id"
        elif role == "bits":
            size = count(sum(part.size for part in layout.parts), "bit")
        else:
            size = "length varies" if layout.least != layout.most else f"{layout.least:#x} bytes" if in_hex else count(layout.least, "byte")
        summary = tag("p", self.text(panel["summary"], names), "note lead") if "summary" in panel else ""
        strip = "" if role == "key" else self.strip(layout, place, "bit" if role == "bits" else "byte")
        first = panel is self.definitions.formats[name]["panel"][0]
        rust = self.declaration(self.rust["formats"].get(name), name, layout) if first else ""
        head = escape(panel["title"]) + " " + tag("span", size, "size")
        if panel.get("closed"):
            return tag("details", tag("summary", head, "head") + summary + strip + tag("ul", rows, "wire"), "msg group")
        return tag("section", tag("p", head, "head") + summary + strip + tag("ul", rows, "wire") + rust, "msg")

    def format_examples(self, name):
        """The examples of a format, taken apart, in a fold. Those of a region with one rectangle or none are drawn, and open."""
        drawn, shown = [], []
        for vector, data in protospec.format_examples(self.definitions, name):
            pieces = protospec.read_format(self.definitions, name, data)
            if name == "Region" and len(pieces) <= 9:
                drawn.append(self.region(pieces))
                continue
            blocks = ""
            for piece in pieces:
                in_hex = piece.part.field is not None and protospec.is_hex(self.definitions, piece.part.field)
                value = LIMITS.get(piece.value, piece.value) if name == "Region" else piece.value
                says = "" if piece.value is None else f": {tag('b', escape(protospec.show(value, in_hex)))}"
                blocks += tag("div", tag("samp", piece.data.hex(" ")) + tag("small", self.label(piece.part) + says), f"x {self.css_kind(piece.part)}")
            origin = "Recorded on Big Sur" if vector["from"] == "recorded" else "Made up, not recorded"
            caption = f"{upper_first(self.text(vector['title']))}. {origin}." + (" The port names are set to 0." if "message" in vector else "")
            shown.append(tag("p", caption, "note") + tag("div", blocks, "wire dump") + self.format_value(name, pieces))
        title = "Example" if len(shown) == 1 else f"{len(shown)} examples"
        return drawn + ([tag("section", tag("details", tag("summary", title) + "".join(shown), "ex"), "msg")] if shown else [])

    def format_value(self, name, pieces):
        """The example as a value of our struct."""
        rust = self.rust["formats"].get(name)
        if rust is None:
            return ""
        by_name = {piece.part.name: piece for piece in pieces}
        lines = tag("span", rust["struct"] + " {", "ln")
        for field in rust["fields"]:
            piece = by_name.get(field["wire"][0])
            value = escape(self.literal(field["type"], piece.value, False)) if piece and piece.value is not None else "/* the rest */"
            lines += tag("span", f"{field['name']}: {tag('u', value)},", "ln in")
        return tag("div", tag("samp", lines + tag("span", "}", "ln"), "code"), "rust-view")

    def region(self, pieces):
        """The words of a region with one rectangle, and the rectangle. An empty one has no picture."""
        blocks = ""
        for piece in pieces:
            name, value = piece.part.name, LIMITS.get(piece.value, piece.value)
            css = {"x": "num", "y": "port"}.get(name, "fix")
            blocks += tag("div", tag("i", piece.part.at) + tag("span", human(name)) + tag("strong", value), f"b {css}")
        title, picture = "An empty region", ""
        if len(pieces) == 9:
            title = "One rectangle"
            top, left, right, bottom = (pieces[at].value for at in (2, 4, 5, 6))

            def text(x, y, says, css, anchor="middle"):
                return tag("text", says, css, x=x, y=y, text_anchor=anchor)

            picture = tag(
                "svg",
                '<rect x="90" y="26" width="180" height="58" rx="2"/>'
                + text(180, 18, f"y = {top}", "edge-y") + text(180, 102, f"y = {bottom}", "edge-y")
                + text(82, 59, f"x = {left}", "edge-x", "end") + text(278, 59, f"x = {right}", "edge-x", "start"),
                "region",
                viewBox="0 0 360 110",
                role="img",
                aria_label=f"A rectangle from x {left} to {right} and from y {top} to {bottom}",
            )
        size = tag("span", count(4 * len(pieces), "byte"), "size")
        return tag("section", tag("p", f"{title} {size}", "head") + tag("div", blocks, "strip") + picture, "msg")

    def errors(self, routine, definition, names):
        items, samples = "", self.definitions.samples(routine)
        errors = definition.get("error", [])
        for error in errors:
            text = self.fact(error, names, "when")
            if error.get("recorded") or [each["code"] for each in errors].count(error["code"]) == 1:
                refused = self.definitions.refused(routine, error["code"]).items()
                seen = [f"{number} of {samples[group]}" + (f" in {tag('i', group)}" if group != MAIN else "") for group, number in refused]
                text += tag("small", "Seen: " + ", ".join(seen)) if seen else ""
            items += tag("li", tag("code", error["code"]) + tag("span", text))
        title = "Errors, which no reply carries" if definition.get("one_way") else "Errors"
        return tag("div", tag("p", title, "label") + tag("ul", items), "errors") if items else ""

    # --- The list of all routines ---

    def subsystem(self, title, port, stubs, not_typed):
        """The routines of one part of the message table. `not_typed` has the mark of each that is only on that page."""
        documented, rows = self.definitions.routines, []
        for name, stub in sorted(stubs.items(), key=lambda item: int(item[1]["msgh_id"])):
            number, said = stub["msgh_id"], ""
            if name in documented:
                known, said = routine_marks(self.definitions, name), self.text(documented[name]["summary"])
                shown = tag("a", name, "name", href=self.link(name))
            else:
                least, most = stub["min_request_size"], stub["max_request_size"]
                said = f"{least} bytes" if least == most else f"{least} to {most} bytes" if most else f"{least} bytes or more"
                said += ", has descriptors" if stub["request_complex"] == "yes" else ""
                known = marks_of_routine(["binary", not_typed.get(name)])
                shown = tag("a", name, "name", href=self.link("page:not-typed")) if name in not_typed else tag("span", name, "name")
            # The ids of the client's two parts are the same.
            anchor = number if port else f"{title.lower()}-{number}"
            row = tag("span", number, "number") + tag("span", known, "how") + tag("span", f"{shown} {tag('small', said)}")
            rows.append(tag("li", row, id=anchor, **({"data_documented": ""} if name in documented else {})))
        numbers = [int(stub["msgh_id"]) for stub in stubs.values()]
        chips = tag("span", f"{port} port", f"pill {port}") if port else tag("span", "sent to a client", "pill plain")
        chips += tag("span", f"{min(numbers)} to {max(numbers)}", "samples")
        chips += tag("span", f"{len(set(stubs) & set(documented))} of {len(stubs)} documented", "samples")
        return self.block([tag("div", chips, "chips"), tag("ul", "".join(rows))])

    # --- What is not known ---

    def unknowns(self, subjects):
        """Everything that is unknown, in a fold for each subject. `subjects` has the routines of each."""
        types = self.definitions.types
        groups = [(title, [(f"[{name}]", *self.unknown_of(name)) for name in names]) for title, names in subjects]
        groups.append(("Shared formats", [(f"[{protospec.words(name)}]({protospec.topic(name)})", *self.unknown_in_format(name)) for name in self.definitions.formats]))
        groups.append(("Types", [(f"[{name}]", *self.unknown_in_type(name)) for name in types]))
        out = []
        for title, rows in groups:
            rows = [(link, items, number) for link, items, number in rows if number]
            inner = "".join(tag("li", self.text(link) + tag("ul", "".join(tag("li", item) for item in items))) for link, items, _ in rows)
            total = tag("span", sum(number for _, _, number in rows), "count")
            if rows:
                out.append(tag("details", tag("summary", f"{escape(title)} {total}") + tag("ul", inner), "fold unknowns"))
        return self.block(out)

    def unknown_items(self, definition, places, names=()):
        """The lines for one definition, and how many unknowns they are. `places` has where its fields are, and of each field
        that is unknown its name, or `None`, where it is, and what is said about it. Those of which nothing is said are on one
        line."""
        items = [self.text(each["text"], names) for each in definition.get("unknown", [])]
        number = len(items) + sum(len(fields) for _, fields in places)
        for where, fields in places:
            bare = [name for name, _, text in fields if name and not text]
            if nameless := [at for name, at, text in fields if not name and not text]:
                # At an offset, except for an event's field, which has a number.
                at = "at " if nameless[0].startswith("at ") else ""
                bare.append(f"the field{'s' if len(nameless) > 1 else ''} {at}{listing([each.removeprefix(at) for each in nameless])}")
            if bare:
                items.append(f"{where}: {listing(bare)}.")
            items += [f"{where}, {name or f'the field {at}'}: {self.text(text, names)}" for name, at, text in fields if text]
        return items, number

    def unknown_parts(self, parts):
        found = [part for part in parts if "unknown" in part.field]
        places = [part.offset() if part.role == "key" else f"at {part.offset()}" for part in found]
        return [(tag("b", self.label(part)) if "name" in part.field else None, at, part.field["unknown"]) for part, at in zip(found, places)]

    def unknown_of(self, routine):
        ways = {way: self.fields(routine, way) for way in ("request", "reply")}
        places = [(way.capitalize(), self.unknown_parts(parts)) for way, parts in ways.items()]
        return self.unknown_items(self.definitions.routines[routine], places, {part.name for parts in ways.values() for part in parts})

    def unknown_in_format(self, name):
        definition, places = self.definitions.formats[name], []
        for panel in definition.get("panel", []):
            parts = protospec.panel_layout(self.definitions, panel, definition.get("size")).fields()
            places.append((escape(panel["title"]), self.unknown_parts(parts)))
        return self.unknown_items(definition, places)

    def unknown_in_type(self, name):
        definition, at, fields = self.definitions.types[name], 0, []
        for field in definition.get("field", []):
            if "unknown" in field:
                fields.append((tag("b", human(field["name"])) if "name" in field else None, at, field["unknown"]))
            at += protospec.padded(protospec.size_of(field["type"], self.definitions.types, field.get("times", 1)))
        values = []
        for value in definition.get("value", []):
            if "unknown" in value:
                number = protospec.show(value["value"], definition.get("hex")) if "value" in value else value["bit"]
                values.append((tag("code", number), None, value["unknown"]))
        return self.unknown_items(definition, [("Fields", fields), ("Bits" if definition["kind"] == "flags" else "Values", values)])

    def type(self, name):
        definition = self.definitions.types[name]
        chips = tag("span", definition["kind"], "pill plain") + tag("code", definition["wire"] if definition["kind"] == "bytes" else protospec.on_wire(name, self.definitions.types))
        if apple := definition.get("apple"):
            called, where = tag("code", apple["name"]), apple["where"]
            says = {
                "public": f"Apple's name: {called} {mark('public')} {where}",
                "binary": f"Apple's name: {called} {mark('binary')} {where}",
                "community": f"Called {called} in a header from the community, {where}",
            }[apple["source"]]
            chips += tag("span", says, "samples")
        out = [tag("div", chips, "chips"), tag("p", self.fact(definition, key="summary"))]
        out += [self.type_fields(definition), self.type_values(definition)]
        if life := definition.get("life"):
            lines = [("Made by", "made_by"), ("Ends with", "ends_with"), ("After that", "after")]
            said = [f"{tag('dt', label)}{tag('dd', self.text(life[key]))}" for label, key in lines if key in life]
            said[-1] = said[-1].removesuffix("</dd>") + f"&nbsp;{mark(life['evidence'], in_text=True)}</dd>"
            out.append(tag("dl", "".join(said), "life"))
        out.append(self.requirements(name, definition.get("rule", [])))
        out.append(self.fold("What Big Sur does", [self.fact(fact) for fact in definition.get("fact", [])]))
        out.append(self.fold("Not known", [self.text(each["text"]) for each in definition.get("unknown", [])]))
        users = [
            routine
            for routine, message in self.definitions.routines.items()
            if any(self.has(field["type"], name) for way in ("request", "reply") for field in message.get(way, []))
        ]
        out.append(self.fold("Used by", [self.text(f"[{routine}]") for routine in users]))
        return self.block(out)

    def has(self, kind, name):
        """Whether a type is this one, or a structure with it."""
        inside = self.definitions.types.get(kind, {}).get("field", [])
        return kind == name or any(self.has(field["type"], name) for field in inside)

    def type_fields(self, definition):
        """The fields of a structure, each at its offset in it."""
        if definition["kind"] != "struct":
            return ""
        rows, at, types = "", 0, self.definitions.types
        names = {field["name"] for field in definition["field"] if "name" in field}
        for field in definition["field"]:
            name = tag("b", human(field["name"])) if "name" in field else tag("b", "Unknown", "nameless")
            text = self.text(field.get("meaning", field.get("unknown", "")), names)
            text = f"Not known. {text}".rstrip() if "unknown" in field else text
            what = tag("span", name + " " + self.type_of(field), "what") + tag("span", text, "means")
            what += mark(field["evidence"]) if "evidence" in field else tag("span", "")
            rows += tag("li", tag("span", at, "off") + what, "unk" if "unknown" in field else "num")
            at += protospec.padded(protospec.size_of(field["type"], types, field.get("times", 1)))
        return tag("section", tag("p", f"Fields {tag('span', count(at, 'byte'), 'size')}", "head") + tag("ul", rows, "wire"), "msg")

    def type_values(self, definition):
        rows = ""
        in_hex = definition.get("hex")
        for value in definition.get("value", []):
            number = value.get("bit", value.get("value"))
            name = tag("b", escape(value["name"])) if "name" in value else tag("b", "No name" if "meaning" in value else "Not known", "nameless")
            if "apple" in value:
                name += " " + tag("samp", escape(value["apple"]))
            text = self.text(value.get("meaning") or value["unknown"])
            what = tag("span", name, "what") + tag("span", text, "means") + mark(value["evidence"])
            rows += tag("li", tag("span", protospec.show(number, in_hex and "bit" not in value), "off") + what, "num" if "meaning" in value else "unk")
        if "other_values" in definition:
            what = tag("span", tag("b", "Any other", "nameless"), "what")
            what += tag("span", self.text(definition["other_values"]), "means") + mark(definition["other_values_evidence"])
            rows += tag("li", tag("span", "", "off") + what, "fix")
        if not rows:
            return ""
        head = "Bits" if definition["kind"] == "flags" else "Values"
        return tag("section", tag("p", head, "head") + tag("ul", rows, "wire values"), "msg")

    def block(self, parts):
        text = tag("div", "\n" + "\n".join(part for part in parts if part) + "\n", "entry")
        if re.search(r"\n\s*\n", text):
            raise RenderError("a blank line would end the HTML")
        return text


def legend(renderer):
    items = " · ".join(tag("span", f"{mark(evidence)} {meaning}") for evidence, (_, meaning) in MARKS.items())
    return tag("p", f"{items}. {tag('a', 'More', href=renderer.link('page:marks'))}", "legend")


def routine_marks(definitions, name):
    """The marks of a routine as a whole: how we know it, and not every fact in it."""
    routine, samples = definitions.routines[name], definitions.samples(name)
    parts = [*routine.get("request", []), *routine.get("reply", []), *routine.get("error", [])]
    known = {
        "mac": samples,
        "run": not samples and any(fact["evidence"] == "run" for fact in routine.get("fact", [])),
        "binary": "binary" in [routine.get("one_way_evidence"), *(part.get("evidence") for part in parts)],
        "inferred": routine.get("summary_evidence") == "inferred",
    }
    if not any(known.values()):
        raise RenderError(f"{name}: nothing in its definition says how we know it")
    return marks_of_routine([evidence for evidence in known if known[evidence]])


def marks_of_routine(known):
    return "".join(mark(evidence, meaning=meaning) for evidence, meaning in ROUTINE_MARKS.items() if evidence in known)


def routine_legend():
    marks = " · ".join(f"{mark(evidence, meaning=meaning)}&nbsp;{meaning}" for evidence, meaning in ROUTINE_MARKS.items())
    return tag("p", f"Here a mark is about the routine as a whole: {marks}.", "legend")


def finder():
    """The filter of the list of routines. It is hidden until routines.js makes it work."""
    choices = "".join(
        f'<label><input type="radio" name="kind" value="{value}"{checked}><span>{text}</span></label>'
        for value, text, checked in (("all", "All", " checked"), ("documented", "Documented", ""), ("other", "Not documented", ""))
    )
    field = '<input type="search" placeholder="Name or id" aria-label="Find a routine by its name or id" autocomplete="off" autocapitalize="off" spellcheck="false">'
    return f'<div class="finder" role="search" hidden>{field}<fieldset><legend>Show</legend>{choices}</fieldset><output></output></div>'


def switch():
    """The choice between the two views. It works without JavaScript; protocol.js remembers it and keeps the reader's place."""
    choices = "".join(
        f'<label><input type="radio" name="view" value="{view}" class="view-{view}"{checked}><span>{text}</span></label>'
        for view, text, checked in (("bytes", "Bytes", " checked"), ("rust", "Rust", ""))
    )
    return f'<fieldset class="view"><legend>Show messages as</legend>{choices}</fieldset>'


def quiz(source, exam=None):
    """A question with its choices. quiz.js makes them buttons; without it the answer is in the closed part.

    `exam` is for a question of an exam: its number, how many there are, and a function that finds a chapter by its file
    name and gives its place in the book, its address and its title."""
    kind = "an exam question" if exam else "a quiz"
    try:
        said = tomllib.loads(source)
    except tomllib.TOMLDecodeError as error:
        raise RenderError(f"{kind} is not TOML: {error}") from error
    choices = said.get("choice", [])
    if not isinstance(choices, list) or len(choices) < 2:
        raise RenderError(f"{kind} needs two `[[choice]]` or more")
    for owner, keys in [(said, ["question", "chapter"] if exam else ["question"]), *((choice, ["text", "why"]) for choice in choices)]:
        for key in keys:
            if not str(owner.get(key, "")).strip():
                raise RenderError(f"{kind} lacks a `{key}`")
    right = [choice for choice in choices if choice.get("correct") is True]
    if len(right) != 1:
        raise RenderError(f"{kind} needs one choice with `correct = true`, not {len(right)}")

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
                raise RenderError(f"{kind} has a `code` without text")
            # A blank line would end the block of HTML.
            code = tag("pre", tag("code", escape(said["code"].strip("\n")).replace("\n", "&#10;"), "language-text"))
    inner = tag("p", head, "head") + tag("p", text(said["question"]), "question") + code + tag("ul", items)
    return tag("div", inner + tag("details", tag("summary", "Show the answer") + answer), "msg quiz", **attributes)
