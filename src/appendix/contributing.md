# Keeping this current

Change the entry in the same task as the code or the note that made it out of date. The definitions, the code and this book are in three repositories. Commit and push the definition first, then the new pin of `skylight-protocol` here, with any page that changes. The code comes last, with the new pins of both.

| When | Change |
| --- | --- |
| A new recording | In `skylight-protocol`: add it to `definitions/recordings.toml`, then run `just count` with its folder, which writes the sample counts to `definitions/counts/`. Run `just verify` with the folders of all recordings and correct what it reports. By hand: any "in every sample" that no longer holds, and the recordings named under [Marks and conventions](../reference/reading.md#samples-and-words) |
| A finding in the binary | The row's meaning and its mark. Put how you found it in [Evidence](evidence.md) |
| A routine is typed | Add its definition and its heading on the page for its subject, and remove it from [Recorded but not typed](not-typed.md#recorded-but-not-typed). [Routines by id](../reference/routines-by-id.md) changes by itself |
| A handler changes | The "Our server" line. It starts with one of [five words](../reference/reading.md#samples-and-words). If the server now answers as Big Sur does, or no longer does, also the list of differences under [Known unknowns](unknowns.md#where-our-server-differs-from-big-sur) |
| A routine is typed, or its "Our server" status changes | Its row and the counts in the pinned issue [#132](https://github.com/SugarplumProject/sugarplum/issues/132), which lists every call |
| An issue closes | The "Our server" line, and the constants in the entry that we now understand |
| We understand something that was unknown | Its `unknown` in the definition, or its line at the end of [Known unknowns](unknowns.md#not-understood-yet) |

A finding that is not about one message goes to [The desktop](../desktop/overview.md), on the page where a reader would look for it. If there is no time for that, put it into the [queue](https://github.com/SugarplumProject/macos-internals/blob/main/notes/README.md). Write a fact once, and link to it from elsewhere. What only Darling lacks goes to [What Darling lacks](darling.md).

The build makes the other lists of [Known unknowns](unknowns.md): the recorded and the provisional replies from the "Our server" lines, and what is not understood from the definitions.

The pages write a mark as `[mac]`, `[binary]`, `[run]`, `[inferred]` or `[public]`, and the book shows [the mark itself](../reference/reading.md#marks).

## Entries made from definitions

The entries of all routines, [Shared formats](../reference/formats.md) and [Types](../reference/types.md) come from files in [`definitions/`](https://github.com/SugarplumProject/skylight-protocol/blob/main/definitions/README.md), which explains the format. Change the definition and not the page. The page has only the heading, a line `{{routine NAME}}` or `{{format NAME}}`, and what is about our server, which stays hand-written.

The documentation of our Rust code is generated from the same texts, so a definition that changes is out of date in two places until both are built again: here with the new pin of `skylight-protocol`, and in the [Rust repository](https://github.com/SugarplumProject/rust#readme) with the same pin, where every build generates it. Its check fails if a text of a definition is in no Rust documentation. Describe a field, a value or a rule in the definition, and not in a Rust comment.

The Rust view of a message is made from the definition too, by the same rules as our code, so nothing has to be written down again when a declaration changes. Its link finds the type in the [documentation of our code](https://sugarplumproject.github.io/rust/) by its name.

[Find by name](../reference/find.md) has every routine, type, format and subject. A link from elsewhere, such as one in the Rust documentation, goes to that page with the name behind the `#`, and so stays right when an entry moves. The subjects that a definition can link to, such as `note:levels`, are in `book.toml` with their places.

What an app does with a message is no fact about the server, so it is on the page and not in the definition: in a line `> **Apps:** …` in front of the "Our server" line.

## A new term

Add the word and its meaning to [Terms](../terms.md), and its entry to `preprocessor/terms.toml`, with the plural and other ways to write it. The build then links its first use on each page, except where the page has it in bold and so explains it itself. Set `auto = false` if the word also has an everyday meaning, because a missing link is better than a wrong one.

## A new quiz

A question in the guide is a block of code with the language `quiz`, in TOML: a `question`, then two or more `[[choice]]` with a `text` and a `why`, one of them with `correct = true`. Text in backticks becomes code, and `why` is what the reader sees after picking that choice, so for a wrong one it must not give the answer away.

A question of the [exam](../guide/exam.md) has the language `exam` and is written the same way, with two more keys. `chapter` is the file of the chapter that it is about, such as `"two-apps.md"`, and `code` is optional: text that is shown as it is, below the question. The build numbers the questions. There is only one try, and the reader then sees the `why` of the right answer too.

## A new entry

Copy the definition of a routine of a similar shape. The name is exactly the one in the TSV, because issues link to the heading. Take the offsets from a recording ([`mig-samples.py`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/macos-probe/mig-samples.py) `--routine NAME`); `just check` compares the size with the TSV. Write `unknown` when we do not know, and use `inferred` for a guess with a reason. Then run `just check` in both repositories. To see an entry in the book before you commit it, edit it in this book's own `skylight-protocol` folder: `just serve` watches it.
