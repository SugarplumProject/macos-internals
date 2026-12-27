# The queue of notes

New findings about macOS that are not in the book yet. They are rough on purpose: whoever finds something writes it down in a minute, and somebody else later works it into the book.

There is one file for each topic, such as `launch-services.md`. Add to the end of the file that fits best, or start a new one. Don't sort, merge or polish.

Facts about the messages between apps and WindowServer don't go here but into the [definitions](https://github.com/SugarplumProject/skylight-protocol/blob/main/definitions/README.md).

## An entry

The wording can be rough. The line below the heading can't be found out later, so it has to be complete:

```markdown
## What it is about, in a few words

2026-12-27 · 20G1443 · [run] · SugarplumProject/sugarplum#104

What happens, in your own words. What you saw first, then what you conclude from it, marked as [inferred].
```

- **The date, and the build of macOS.**
- **How we know it**: `[mac]`, `[binary]`, `[run]` (on Darling, so a Mac may differ), `[inferred]` or `[public]`. If parts of the entry differ, mark each.
- **Where it comes from**: an issue, a pull request or the name of a run.

This repository is public: no Apple code, disassembly, raw logs, credentials, names of people or paths of a computer.

## Into the book

The `/book-notes` skill of [Sugarplum](https://github.com/SugarplumProject/sugarplum) takes entries out of the queue. An entry is removed in the same commit that puts its facts into the book, or that says why they were dropped. If a new finding contradicts the book, correct the book now and don't queue it.
