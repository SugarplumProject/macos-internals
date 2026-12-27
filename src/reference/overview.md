# How to use the reference

How to read and answer the Mach messages that Apple's SkyLight sends to WindowServer. Use it to look up one routine: its id, port, layout, how sure we are, and what our server does with it. How we found things out, and how the parts work together, is in the [evidence and working notes](../appendix/evidence.md).

Build: Big Sur `20G1443`, Intel `x86_64`. Written December 22, 2026. "Our server" is [Sugarplum](https://github.com/SugarplumProject/sugarplum)'s WindowServer, at the commit that pins this book as its `macos-internals` submodule.

- [Terms](../terms.md): the words this book uses
- [Marks and conventions](reading.md)
- [Wire rules](wire-rules.md)
- [Types](types.md): the named types of the entries
- [Shared formats](formats.md): regions, property lists, wakeups, events, shared pages, connecting, window backing
- Routines: [sessions, connections and processes](connections.md), [windows](windows.md), [displays, color, Spaces and the menu bar](displays-and-spaces.md), [events and input](events.md)
- [Routines by id](routines-by-id.md): every routine, also those that are not documented
- [Recorded but not typed](../appendix/not-typed.md)
- [Known unknowns](../appendix/unknowns.md)
- [Keeping this current](../appendix/contributing.md)
