# Inside the macOS Desktop

What we have learned about how macOS works while building [Sugarplum](https://github.com/SugarplumProject/sugarplum), which runs the macOS UI on Linux using [Darling](https://www.darlinghq.org/): IPC protocols, private symbol ABIs, startup order, undocumented behavior. Most of it is about Big Sur 11.7.11 (`20G1443`, Intel).

## The book

**[Read it online](https://sugarplumproject.github.io/macos-internals/).** The book is about how Mac apps talk to WindowServer, and about the rest of the desktop around it. It is built with [mdBook](https://rust-lang.github.io/mdBook/) from `src/`, and every push to `main` publishes it. `just serve` opens a local copy.

| Part | Holds |
| --- | --- |
| [Guide](src/introduction.md) | How Mac apps and WindowServer work together, told as the story of trying to replace WindowServer. Not a tutorial. Read it in order. |
| [The desktop](src/desktop/overview.md) | How apps start, activation, menus, the Dock and what else is around WindowServer. For looking things up. |
| [Reference](src/reference/overview.md) | The wire rules, the shared formats, and every routine we understand |
| [Appendices](src/appendix/evidence.md) | The evidence, what is not known yet, and [how to keep the book current](src/appendix/contributing.md) |

The facts about each routine are data in [`skylight-protocol`](https://github.com/SugarplumProject/skylight-protocol), a submodule here. [`skylight-idl`](https://github.com/SugarplumProject/skylight-idl), the tool for their language, makes the reference from them while mdBook builds the book ([`book.toml`](book.toml) has its settings), so clone with `--recurse-submodules`, or run `git submodule update --init`.

## Adding a finding

**A new finding goes into the queue, [`notes/`](notes/README.md)**, and from there into the book. If the book is wrong, correct the book. [Keeping this current](src/appendix/contributing.md) says what goes where.

Summarize in your own words. No Apple code, disassembly or decompiler listings, raw logs or credentials. Plans, status and gaps belong in [issues](https://github.com/SugarplumProject/sugarplum/issues).

## Issues

Issues are kept in one place, the [Sugarplum repository](https://github.com/SugarplumProject/sugarplum/issues). This repository has none of its own. In a commit message, name an issue in full: `SugarplumProject/sugarplum#128`.

## Checks

`just check` tests the [scripts](preprocessor/guide.py) that make the questions of the guide and link the terms, builds the book, and checks the links in the files and in the book. The dev shell (`nix develop`, or direnv) has what it needs.

## License

[Mozilla Public License 2.0](LICENSE).

_Not affiliated with, authorized, sponsored or endorsed by Apple Inc. macOS is Apple's. This repository has no Apple software, code or disassembly. See [Legal](https://github.com/SugarplumProject/sugarplum/blob/main/docs/LEGAL.md)._
