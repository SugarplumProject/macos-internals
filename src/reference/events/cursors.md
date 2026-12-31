# Cursors

## IsCursorRegistered

{{routine IsCursorRegistered}}

> **Our server:** answered. `com.apple.coregraphics.Arrow` and `com.apple.coregraphics.IBeam` are known, and what was [registered](#registercursorimages).

## SetRegisteredCursor

{{routine SetRegisteredCursor}}

> **Our server:** stored. The cursor on screen does not change.

## RegisterCursorImages

{{routine RegisterCursorImages}}

> **Apps:** TextEdit registers `com.apple.cursor.34`, and Dock `com.apple.cursor.13` for the app switcher. [mac] TextEdit's is for the session, which is why another TextEdit finds it. [binary]

> **Our server:** stored. It keeps the name, not the pixels: the compositor draws the cursor, so the one on screen does not change. It keeps at most 256 names for the session and 256 for each connection, and answers 1000 for more. The seed counts the cursors that were taken as they were registered. The scoreboard stays zeroed, so an app always finds that its cursor was replaced.

## GetCursorScale

{{routine GetCursorScale}}

> **Our server:** answered. The compositor draws the cursor at one size, so it is 1.0.

## ForceWaitCursorActive

{{routine ForceWaitCursorActive}}

> **Our server:** provisional. Not acted on: the compositor has no wait cursor.

## ShowCursor

{{routine ShowCursor}}

> **Our server:** answered. With `reset` from the front app, the cursor that [ObscureCursor](#obscurecursor) hid is shown and every connection gets [notification](../formats/events.md#notification) 1508. Without it nothing happens, because no connection can hide the cursor with `HideCursor`.

## ObscureCursor

{{routine ObscureCursor}}

> **Apps:** AppKit asks while the user types in TextEdit. [mac]

> **Our server:** answered. Only the front app may hide the cursor; others get 0 and nothing happens. The cursor is back once the pointer is at another place. Every connection gets [notification](../formats/events.md#notification) 1507 and then 1508. The DRM backend stops drawing it, the nested one hides the host's cursor over its window, and screenshots with a cursor go without.
