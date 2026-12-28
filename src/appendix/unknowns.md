# Known unknowns

What the server does not do yet, and what nobody knows. The build makes these lists from the entries and the definitions.

## Replies copied from recordings

Each has a sub-issue of [#109](https://github.com/SugarplumProject/sugarplum/issues/109), which closes when the server generates the reply and we understand its fields.

{{our-server recorded}}

GetDisplaySystemState still has one as well ([#110](https://github.com/SugarplumProject/sugarplum/issues/110)): the server builds the [state](../reference/displays-and-spaces/displays.md#display-state), but some of its values are the reference VM's and nobody can explain them yet.

GetPortStreamOutofline is a sub-issue too ([#120](https://github.com/SugarplumProject/sugarplum/issues/120)), although its [entry](../reference/events/receiving.md#getportstreamoutofline) says answered: the server builds the stream itself, in layouts copied from recorded events.

## Other stand-ins

The server accepts these and does nothing, or gives a fixed answer. [#108](https://github.com/SugarplumProject/sugarplum/issues/108) is the issue for those that link to it.

{{our-server provisional}}

## Where our server differs from Big Sur

In what it answers. The entries say how.

- [CopySpacesForWindows](../reference/displays-and-spaces/spaces.md#copyspacesforwindows)
- [GetWindowSnappingRects2](../reference/windows/geometry.md#getwindowsnappingrects2)
- [GetNextToFrontProcess](../reference/connections/processes.md#getnexttofrontprocess)
- [ReleaseKeyFocusWithID](../reference/connections/processes.md#releasekeyfocuswithid)
- [SetWindowTransform](../reference/windows/geometry.md#setwindowtransform)
- [SetWindowOriginRelativeToWindow](../reference/windows/geometry.md#setwindoworiginrelativetowindow)
- [SetWindowProperty](../reference/windows/attributes.md#setwindowproperty)
- [PlaceTap](../reference/events/taps.md#placetap)
- [ReleaseEventTap](../reference/events/taps.md#releaseeventtap)

## Not understood yet

{{unknowns}}

Not in the definitions:

- The fields of the [shared pages](../reference/formats/shared-pages.md#shared-pages), apart from the few that are listed there.
- About eight fields of the [display state](../reference/displays-and-spaces/displays.md#display-state).
- The operations of [TransactionCommitAsync](../reference/windows/ordering.md#transactioncommitasync) other than eight.
- The packed data of [WindowQuery](not-typed.md#recorded-but-not-typed).
