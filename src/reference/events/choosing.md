# Choosing events

## SetWindowEventMask

{{routine SetWindowEventMask}}

> **Our server:** stored. Event routing does not use it.

## SetBackgroundEventMaskAndShape

{{routine SetBackgroundEventMaskAndShape}}

> **Our server:** answered. Reads the shape as desktop coordinates. A release goes only to the connections that got the press, so a mask with releases and no presses, such as 0x4000014, gets nothing.

## SetGestureEventSubmask

{{routine SetGestureEventSubmask}}

> **Our server:** stored. No gesture event is sent yet.

## CoalesceEventsInMask

{{routine CoalesceEventsInMask}}

> **Our server:** stored. Events are not merged by it.

## SetPressureConfigurationOverride

{{routine SetPressureConfigurationOverride}}

> **Our server:** provisional. Checked and not acted on: there is no such trackpad. Big Sur also sets status 1001 for a plist that is not a [valid configuration](regions.md#trackingregionsetforceconfig) [binary]; ours does not check that.

## SetEventCapture

{{routine SetEventCapture}}

> **Apps:** Only the app switcher asks for it. [mac]

> **Our server:** stored, with the statuses above. No effect: events go where they would without it.

## PostBroadcastNotification

{{routine PostBroadcastNotification}}

> **Apps:** Dock sends 1200 with `newo` as it starts, 1201 with the 24 bytes of [SetDockRectWithReason](../displays-and-spaces/appearance-and-dock.md#setdockrectwithreason) before it sets a new rectangle, and 1202 with `aleA` as the app switcher opens. [mac]

> **Our server:** answered, by the rules above. A connection that has named an empty list counts as one that named none.
