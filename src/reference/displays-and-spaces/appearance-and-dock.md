# Appearance and the Dock

## GetAppearanceTheme

{{routine GetAppearanceTheme}}

> **Our server:** answered. The constant 0.

## GetSystemUIHasRTLDirection

{{routine GetSystemUIHasRTLDirection}}

> **Our server:** answered. The constant 0.

## GetDockRectWithReason

{{routine GetDockRectWithReason}}

> **Our server:** answered. What [SetDockRectWithReason](#setdockrectwithreason) set or, without that, where the Dock's window has pixels.

## SetDockRectWithReason

{{routine SetDockRectWithReason}}

> **Apps:** Dock sends the same 24 bytes with [PostBroadcastNotification](../events/choosing.md#postbroadcastnotification) 1 or 2 ms earlier. [mac]

> **Our server:** stored, until the connection closes. Any client may set it. Windows snap to it, rounded to whole points.
