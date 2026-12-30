# Events and wakeups

## Wakeup

{{format Wakeup}}

> **Our server:** sends one when it queues something for a connection that has no wakeup pending. Ours has no voucher.

## Event stream

{{format EventStream}}

The code is [`event_stream`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_connection/event_stream/index.html).

## Event

{{format Event}}

These are the fields that were recorded, also those that we don't understand. Only some rare events of type 14 have two more. What each value of the field `type` means is in the entry of its type, `EventType`, under [Types](../types.md). In our code, [`FieldId`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_connection/event_stream/struct.FieldId.html) has a constant for each.

## Notification

{{format Notification}}

## Status item events

{{format StatusItemEvents}}

> **Apps:** SystemUIServer does not name them among the kinds it wants; it was woken for others that came with them. [mac]

> **Our server:** sent. A wakeup for 1310 or 1311 follows the rule for every notification: only if the connection's interests have the kind, or it never named any.

## Key focus events

{{format KeyFocusEvents}}

> **Our server:** sent, but not the copies. A connection without the bit of the first three kinds that has the one of 0xf105 is sent that if its typing focus changes. The connection or app that has the typing focus after another was dropped is told so too, which Big Sur does not do.
