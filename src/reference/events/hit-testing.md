# Finding the window at a point

[How the server searches](https://github.com/SugarplumProject/macos-internals/blob/main/events-and-menus.md#which-window-is-at-a-point).

## FindWindow

{{routine FindWindow}}

> **Our server:** answered, from the lookup that input uses. The two bytes at 48 and 52 are not acted on.

## WindowRoutingRecordsForScreenLocation

{{routine WindowRoutingRecordsForScreenLocation}}

> **Our server:** answered, with the one record of the owner: no region here is drawn by another process.

## SetMouseFocusWindow

{{routine SetMouseFocusWindow}}

> **Our server:** provisional. Not acted on.
