# Event taps

A tap gets the events of all apps before the apps do. Our server keeps taps but does not send them events yet ([#159](https://github.com/SugarplumProject/sugarplum/issues/159)).

## PlaceTap

{{routine PlaceTap}}

> **Apps:** FinderKit places a tap for a save or open panel, with the mask `0x1000` (modifier keys changed). [run]

> **Our server:** stored. No client has the right to see keys or to change events. A process may have 256 taps, and they are gone once it has no connection left. The server is not told when a port dies. Tap ids are counted up. Issue [#159](https://github.com/SugarplumProject/sugarplum/issues/159).

## ReleaseEventTap

{{routine ReleaseEventTap}}

> **Our server:** answered. Removes only the tap itself, because it does not know which taps have the same port.

## EnableEventTap

{{routine EnableEventTap}}

> **Our server:** stored. No effect while taps get no events.

## EventTapIsEnabled

{{routine EventTapIsEnabled}}

> **Our server:** answered.
