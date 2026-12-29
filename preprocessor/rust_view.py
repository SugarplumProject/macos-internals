#!/usr/bin/env python3
"""Write rust-view.json: how Sugarplum's Rust code declares each message that has a definition.

    rust_view.py RUST_REPOSITORY [--commit COMMIT] [--output rust-view.json]

It reads the files of a commit, never the working tree, and the ones that a build of that commit generates: it builds the
generator of the commit, in the development shell of the commit, and runs it with the definitions that the book has. That takes
a minute and needs Nix. Each declaration is written with its crate, module and kind, which is what the address of its page in
the Rust documentation is made of. That is built from `main`, so a declaration that was moved or renamed since this commit has
no page until this runs again. The result is committed, and the book is built from it alone. Run it again when a declaration
changes there, or a field here.

Each Rust field is matched to the fields on the wire it stands for, by going through both in order: a field takes as many
words as its type has, and one with a codec (`as Name`) the pieces that the codec writes. What it cannot see is in
rust-view.toml, also which messages the code writes by hand from a struct of another shape: those only get a link. It fails
if something is left over, so a match is never a guess.
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skylight-protocol" / "tools"))
import protospec  # noqa: E402

FORMAT = 2
# In the Rust repository. It reads the definitions from the folder that the variable names.
GENERATOR = "sugarplum-skylight-protocol-generator"
MANIFEST = "crates/skylight-protocol/generator/Cargo.toml"
VARIABLE = "SUGARPLUM_HARNESS_MIG_DEFINITIONS"


class RustError(Exception):
    """A declaration that is missing, or does not fit the wire."""


def without_comments(text):
    return re.sub(r"//.*", "", text)


class Source:
    """The Rust files of one commit and those that its generator writes, without comments. Each line stays where it is. A
    generated file has the name that it would have in the repository, because that decides the address of its page."""

    def __init__(self, repository, commit, definitions):
        self.repository = repository
        self.commit = self.git("rev-parse", commit).decode().strip()
        with tempfile.TemporaryDirectory() as folder:
            # Nix refuses a path through a symbolic link, such as the /var of macOS.
            root, generated = (Path(folder).resolve() / name for name in ("rust", "generated"))
            with tarfile.open(fileobj=io.BytesIO(self.git("archive", self.commit))) as archive:
                archive.extractall(root, filter="data")
            if not (root / MANIFEST).is_file():
                raise RustError(f"commit {self.commit[:12]} has no {MANIFEST}")
            self.generate(root, definitions, generated)
            self.files = {}
            for base in (root, generated):
                for path in sorted([*base.glob("crates/skylight-protocol/**/*.rs"), *base.glob("crates/models/**/*.rs")]):
                    name = path.relative_to(base).as_posix()
                    if "/src/" in name and "/tests" not in name:
                        self.files[name] = without_comments(path.read_text(encoding="utf-8"))

    def git(self, *arguments):
        return subprocess.run(["git", "-C", str(self.repository), *arguments], check=True, capture_output=True).stdout

    @staticmethod
    def generate(root, definitions, generated):
        """Run the generator. Its own words say what is wrong, such as definitions that it can't read."""
        # `path:` because an archive is no Git repository.
        cargo = ["nix", "develop", f"path:{root}", "-c", "cargo", "run", "--quiet", "--locked", "--package", GENERATOR]
        environment = os.environ | {VARIABLE: str(Path(definitions).resolve())}
        try:
            done = subprocess.run([*cargo, "--", "--all", str(generated)], cwd=root, env=environment, capture_output=True)
        except FileNotFoundError as error:
            raise RustError("no program `nix`, which has what the generator needs") from error
        if done.returncode:
            raise RustError(f"{GENERATOR} failed: {done.stderr.decode().strip()}")

    def find(self, pattern):
        """Every match: the file, its text and the match."""
        for name, text in self.files.items():
            for match in re.finditer(pattern, text, re.M):
                yield name, text, match

    def one(self, pattern, what):
        found = list(self.find(pattern))
        if len(found) != 1:
            raise RustError(f"{len(found)} declarations of {what}")
        return found[0]


def place(path, kind):
    """Where the Rust documentation has an item: `crates/skylight-protocol/window/src/lists/replies.rs` is the module
    `lists/replies` of the crate `sugarplum_skylight_protocol_window`."""
    folder, _, module = path.partition("/src/")
    crate = "sugarplum_" + re.sub(r"\W", "_", folder.removeprefix("crates/").removesuffix("/meta"))
    module = re.sub(r"(^|/)(lib|mod)$", "", module.removesuffix(".rs"))
    return {"crate": crate, "module": module, "kind": kind}


def block(text, start):
    """What is between the brace at or after `start` and the one that closes it."""
    start = text.index("{", start)
    depth = 0
    for at in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[at], 0)
        if depth == 0:
            return text[start + 1 : at]
    raise RustError("a brace that is never closed")


def fields(text):
    """The fields of a struct or a macro: name, type and codec."""
    text = re.sub(r"#\[[^\]]*\]", "", text)
    found, depth, piece = [], 0, ""
    for letter in text + ",":
        depth += {"<": 1, "(": 1, "[": 1, ">": -1, ")": -1, "]": -1}.get(letter, 0)
        if letter == "," and depth == 0:
            if piece.strip():
                name, _, kind = piece.replace("pub ", "").partition(":")
                kind, _, codec = kind.partition(" as ")
                found.append((name.strip(), " ".join(kind.split()), codec.strip().partition("<")[0]))
            piece = ""
        else:
            piece += letter
    return found


def words_of_types(source):
    """How many 4-byte words each type is on the wire, and the types that only wrap a number."""
    words, wrappers = {"u32": 1, "i32": 1, "f32": 1, "bool": 1, "u64": 2}, set()
    for _, _, match in source.find(r"wire!\((newtype|bitflags) (Field|u64):([^)]*)\)"):
        for name in re.findall(r"\w+", match[3]):
            words[name] = 1 if match[2] == "Field" else 2
            if match[1] == "newtype":
                wrappers.add(name)
    for _, _, match in source.find(r"^impl Field for (\w+)"):
        words[match[1]] = 1
    composed = []
    for _, text, match in source.find(r"^impl(?:<[^>]*>)? Words for (\w+)(?:<[^>]*>)? "):
        if match[1] != "T":  # every `Field`, which is one word
            composed.append((match[1], block(text, match.start())))
    # Those that name the runs of other types come last.
    for name, text in sorted(composed, key=lambda each: "::RUNS[0]" in each[1]):
        words[name] = words_of_runs(name, text, words)
    return words, wrappers


def words_of_runs(name, text, words):
    """How many words the `RUNS` of a type are. A number of less than a word fills one, unless there are several of it. `words`
    has the types whose first run, which is their only one, can be part of it."""
    runs = re.search(r"const RUNS: &'static \[Run\] = ([^;]+(?:; \d+[^;]*)?);", text)
    if not runs:
        raise RustError(f"`{name}` has no `RUNS`")
    value = " ".join(runs[1].split())
    if array := re.fullmatch(r"<\[(?:T|u32|i32|f32); (\d+)\]>::RUNS", value):
        return int(array[1])
    if same := re.fullmatch(r"([ui]32|u64)::RUNS", value):
        return 2 if same[1] == "u64" else 1
    sizes = {"8": 1, "16": 2, "32": 4, "64": 8}
    count, rest = 0, value.removeprefix("&[").removesuffix("]")
    other = r"(\w+)(?:::<[^>]*>)?::RUNS\[0\]"
    for part in re.findall(other, rest):
        if part not in words:
            raise RustError(f"how many words is `{part}`, which `{name}` has?")
        count += words[part]
    rest = re.sub(other, "", rest)
    run = r"Run::one\((?:Number::[A-Z](\d+)|\w+::NUMBER)\)|Run \{ number: Number::[A-Z](\d+), times: (\d+),? \}"
    for one, several, times in re.findall(run, rest):
        size = sizes[several] * int(times) if several else sizes[one or "32"]
        count += (size + 3) // 4
    if not count or re.sub(run, "", rest).strip(", "):
        raise RustError(f"how many words are the `RUNS` of `{name}`, {value}?")
    return count


class View:
    def __init__(self, source, definitions, extra):
        self.source, self.definitions, self.extra = source, definitions, extra
        self.words, self.wrappers = words_of_types(source)
        self.words |= {name: known["words"] for name, known in extra.get("types", {}).items() if "words" in known}
        self.used = set()

    def request(self, routine):
        """The request's declaration, and the Rust type of its reply."""
        number = self.definitions.routines[routine]["id"]
        routine = self.extra.get("names", {}).get(routine, routine)
        found = list(self.source.find(rf"^request! \{{\s*(?:#\[[^\]]*\]\s*)*({routine}) = {number} -> ([^{{\n}}]+)"))
        if found:
            name, text, match = found[0]
            rest = text[match.end() :].lstrip()
            declared = fields(block(text, match.end())) if rest.startswith("{") else []
            if rest.startswith("ports"):
                declared = [(each, "PortHandle", "Port") for each, _, _ in fields(block(rest, 0))]
                after = rest[rest.index("}") + 1 :].lstrip()
                declared += fields(block(after, 0)) if after.startswith("body") else []
            return {"struct": routine, **place(name, "struct"), "fields": declared}, match[2].strip()
        name, text, match = self.source.one(rf"^pub struct ({routine})\b", routine)
        _, impl_text, impl = self.source.one(rf"^impl RequestMessage for {routine} ", f"the message of {routine}")
        body = block(impl_text, impl.start())
        if f"MessageId({number})" not in body:
            raise RustError(f"{routine} has another id than {number}")
        reply = re.search(r"type Reply = ([^;]+);", body)[1]
        codecs = self.extra.get("codecs", {}).get(routine, {})
        declared = [(field, kind, codecs.get(field, "")) for field, kind, _ in fields(block(text, match.end()))]
        return {"struct": routine, **place(name, "struct"), "fields": declared}, reply

    def reply(self, routine, kind):
        """The reply's declaration, from what the request says its reply is."""
        routine = self.extra.get("names", {}).get(routine, routine)
        if kind in ("bool", "()"):
            return {"struct": kind, "fields": [("", "bool", "")] if kind == "bool" else []}
        if kind == "ArrayReply<Self>":
            name, _, _ = self.source.one(r"^pub struct ArrayReply\b", "ArrayReply")
            _, impl_text, impl = self.source.one(rf"^impl ArrayRoutine for {routine} ", f"the array of {routine}")
            array = re.search(r"type Array = ([^;]+);", block(impl_text, impl.start()))[1]
            return {"struct": f"ArrayReply<{routine}>", **place(name, "struct"), "fields": [("array", array, "Array")]}
        if words := re.fullmatch(r"WordsReply<Self, (\d+)>", kind):
            name, _, _ = self.source.one(r"^pub struct WordsReply\b", "WordsReply")
            return {"struct": f"WordsReply<{routine}, {words[1]}>", **place(name, "struct"), "fields": [("words", f"[u32; {words[1]}]", "")]}
        for name, text, match in self.source.find(rf"^reply! \{{\s*(?:#\[[^\]]*\]\s*)*({kind}) for {routine}, \d+ bytes"):
            whole = block(text, match.start())
            declared = []
            for section in re.finditer(r"\b(fixed ports|ports|status body|body)\s*\{", whole):
                inside = fields(block(whole, section.start()))
                if section[1] == "fixed ports":
                    declared += [(each, right, "FixedPort") for each, right, _ in inside]
                elif section[1] == "ports":
                    declared += [(each, "PortHandle", "Port") for each, _, _ in inside]
                else:
                    declared += inside
            return {"struct": kind, **place(name, "struct"), "fields": declared}
        return self.declared(kind)

    def declared(self, kind):
        """The declaration of a type of its own."""
        name, text, match = self.source.one(rf"^pub (struct|enum) {kind}\b", kind)
        codecs = self.extra.get("codecs", {}).get(kind, {})
        has_names = re.match(r"[^;(]*\{", text[match.end() :])
        declared = [(field, each, codecs.get(field, "")) for field, each, _ in (fields(block(text, match.end())) if has_names else [])]
        return {"struct": kind, **place(name, match[1]), "fields": declared}

    def size(self, kind):
        if array := re.fullmatch(r"\[(.+); (\d+)\]", kind):
            return self.size(array[1]) * int(array[2])
        name = kind if kind in self.words else kind.partition("<")[0]
        if name not in self.words:
            raise RustError(f"how many words is a `{kind}`?")
        return 4 * self.words[name]

    def match(self, message, declared, absent):
        """The fields with the names of the wire fields that each stands for."""
        parts = [part for part in message.fields() if part.name not in absent]
        descriptors = [part for part in parts if part.role in ("memory", "port")]
        body = [part for part in parts if part.role not in ("memory", "port")]
        half, result, rest = 0, [], None

        def take(queue, wanted):
            if not queue or not wanted(queue[0]):
                raise RustError(f"`{name}` does not fit `{queue[0].name if queue else 'the end of the message'}`")
            return queue.pop(0)

        def counted(memory, keys):
            """The count of a memory. It names the memory, so it is found wherever it is."""
            found = [part for part in body if memory.name in [part.field.get(key) for key in keys]]
            if not found:
                raise RustError(f"`{name}` needs a count of `{memory.name}`")
            body.remove(found[0])
            return found[0].name

        for name, kind, codec in declared:
            entry = {"name": name, "type": kind}
            if codec in ("Port", "FixedPort"):
                entry["wire"] = [take(descriptors, lambda part: part.role == "port").name]
                if codec == "FixedPort":
                    entry["constant"] = True
            elif codec in ("OutOfLine", "OutOfLineList", "Array"):
                memory = take(descriptors, lambda part: part.role == "memory")
                counts = {"OutOfLine": ["size_of"], "OutOfLineList": ["count_of"]}.get(codec, ["size_of", "count_of"])
                entry["wire"] = [memory.name, counted(memory, counts)]
            elif codec in ("InlineBytes", "InlineRegion"):
                size = take(body, lambda part: "size_of" in part.field)
                entry["wire"] = [take(body, lambda part: part.role == "bytes").name, size.name]
            elif codec == "InlineText":
                offset = take(body, lambda part: "ignored" in part.field)
                length = take(body, lambda part: "length_of" in part.field)
                entry["wire"] = [take(body, lambda part: part.role == "text").name, offset.name, length.name]
            elif codec == "List":
                count = take(body, lambda part: "count_of" in part.field)
                entry["wire"] = [take(body, lambda part: part.role == "list").name, count.name]
            elif codec == "Status":
                entry["wire"] = ["status"]
            elif codec == "Rest":
                rest = entry
            elif codec and codec != "NoneIs":
                raise RustError(f"`{name}` has the codec {codec}, which this does not know")
            else:
                left, entry["wire"] = self.size(kind[len("Option<") : -1] if codec == "NoneIs" else kind), []
                while left:
                    part = take(body, lambda part: part.role == "number")
                    size = (part.size + 3) // 4 * 4
                    entry["wire"].append(part.name)
                    if size - half > left:
                        entry["bytes"] = [half, half + left]
                        half += left
                        body.insert(0, part)
                        break
                    if half:
                        entry["bytes"] = [half, size]
                    left -= size - half
                    half = 0
            self.used.add(kind)
            result.append(entry)
        if rest:
            rest["wire"] = [part.name for part in body]
            body.clear()
        if left_over := [part.name for part in descriptors + body]:
            raise RustError(f"nothing stands for {', '.join(left_over)}")
        return result

    def message(self, routine):
        result = {}
        request, reply = self.request(routine)
        layouts = {way: protospec.layout(self.definitions, routine, way) for way in ("request", "reply")}
        for way, declared in (("request", request), ("reply", self.reply(routine, reply) if layouts["reply"] else None)):
            if declared is None:
                continue
            if way in self.extra.get("by-hand", {}).get(routine, []):
                result[way] = {key: value for key, value in declared.items() if key != "fields"} | {"by_hand": True}
            else:
                absent = self.extra.get("absent", {}).get(routine, {}).get(way, [])
                try:
                    result[way] = declared | {"fields": self.match(layouts[way], declared["fields"], absent)}
                except RustError as error:
                    raise RustError(f"{routine}, {way}: {error}") from error
                if absent:
                    result[way]["absent"] = absent
        return result

    def format(self, name, struct):
        """The declaration of a format, matched to its first panel."""
        declared, absent = self.declared(struct), self.extra.get("absent", {}).get(name, [])
        layout = protospec.panel_layout(self.definitions, protospec.panel_of(self.definitions, name))
        try:
            return declared | {"fields": self.match(layout, declared["fields"], absent)} | ({"absent": absent} if absent else {})
        except RustError as error:
            raise RustError(f"{name}: {error}") from error

    def pages(self):
        """Where each type is that is named in a declaration, if it is ours."""
        result = {}
        for name in sorted({name for kind in self.used for name in re.findall(r"\b[A-Z]\w+", kind)}):
            pattern = rf"^\s*pub (struct|enum|type) {name}\b|^(?:uuid_)?newtype! \{{\s*(?:#\[[^\]]*\]\s*)*{name}\b"
            found = [place(path, match[1] or "struct") for path, _, match in self.source.find(pattern)]
            if len(found) == 1:
                result[name] = found[0]
        return result

    def types(self):
        """How to write a value of each type that was used."""
        result = {}
        for kind in sorted(self.used):
            inner = re.fullmatch(r"(?:Vec<(.+)>|\[(.+); \d+\])", kind)
            for name in {kind, (inner[1] or inner[2]) if inner else kind}:
                known = {key: value for key, value in self.extra.get("types", {}).get(name, {}).items() if key != "words"}
                if name in self.wrappers and "literal" not in known:
                    known["literal"] = name + "({})"
                if known:
                    result[name] = known
        return dict(sorted(result.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repository", type=Path)
    parser.add_argument("--commit", default="HEAD")
    parser.add_argument("--definitions", type=Path, default=HERE.parent / "skylight-protocol" / "definitions")
    parser.add_argument("--output", type=Path, default=HERE / "rust-view.json")
    args = parser.parse_args()
    try:
        definitions = protospec.load(args.definitions)
        source = Source(args.repository, args.commit, args.definitions)
        view = View(source, definitions, tomllib.loads((HERE / "rust-view.toml").read_text(encoding="utf-8")))
        messages, problems = {}, []
        for routine in definitions.routines:
            try:
                messages[routine] = view.message(routine)
            except RustError as error:
                problems.append(str(error))
        formats = {name: view.format(name, struct) for name, struct in view.extra.get("formats", {}).items()}
        if problems:
            raise RustError("\n       ".join(problems))
    except (RustError, protospec.DefinitionError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    result = {"format": FORMAT, "commit": source.commit, "messages": messages, "formats": formats, "types": view.types(), "pages": view.pages()}
    args.output.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{args.output.name}: {len(messages)} routines from {source.commit[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
