# Receiving events

## GetPortStreamOutofline

{{routine GetPortStreamOutofline}}

> **Our server:** answered. From the connection's own queue: mouse, scroll, entered, exited, key, flags-changed and activation events, and the notifications of [status items](../formats/events.md#status-item-events) and [broadcasts](choosing.md#postbroadcastnotification). At most 16 KiB per reply, with another wakeup for the rest. The queue holds 256 records; a full one first joins moves, and scrolls of the same phase, for the same window. The payloads of its notifications may take 64 KiB together; past that the oldest of them go, but never the newest. Scroll events have no field 109, the device's own event, and no momentum phase, and a touchpad's phases follow Apple's documentation, not a recording. [#120](https://github.com/SugarplumProject/sugarplum/issues/120).

## GetEventShmem

{{routine GetEventShmem}}

> **Our server:** provisional. The scoreboard has the pointer's position; the rest of it and the event source page are zeroed. All clients get the same scoreboard, and each process an event source page of its own. [#108](https://github.com/SugarplumProject/sugarplum/issues/108).

## GetDevices

{{routine GetDevices}}

> **Our server:** recorded. The reference VM's 827 bytes. [#111](https://github.com/SugarplumProject/sugarplum/issues/111).
