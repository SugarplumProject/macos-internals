# Windows

[Terms](../terms.md) explains the words, and [Marks and conventions](reading.md) the marks and how to read an entry.

Our server treats a window id the same way in every routine here, unless the entry says otherwise. A window that does not exist gets status 1000. A `Get` routine and [WindowIsOrderedIn](windows/ordering.md#windowisorderedin) answer for any window; every other routine gets -304 for a window that the sender may not change. It may change its own, and the [universal owner](connections/state.md#setuniversalowner) those of its process.

- [Creation and attributes](windows/attributes.md)
- [Shadow and appearance](windows/appearance.md)
- [Geometry and regions](windows/geometry.md)
- [Level and ordering](windows/ordering.md)
- [Surfaces](windows/surfaces.md)
- [Backing](windows/backing.md)
