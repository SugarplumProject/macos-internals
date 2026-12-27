# Events and wakeups

## Wakeup

{{format Wakeup}}

> **Our server:** sends one when it queues something for a connection that has no wakeup pending. Ours has no voucher.

## Event stream

{{format EventStream}}

The code is [`event_stream`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_connection/event_stream/index.html).

## Event

{{format Event}}

These are the fields that are understood. Fields that are always 0, or whose meaning is unknown, are left out; [`FieldId`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_connection/event_stream/struct.FieldId.html) has them.

## Notification

{{format Notification}}

## Status item events

{{format StatusItemEvents}}

> **Our server:** sent. A wakeup for 1310 or 1311 follows the rule for every notification: only if the connection's interests have the kind, or it never named any.

## Key focus events

{{format KeyFocusEvents}}

> **Our server:** sent, but not the copies. A connection without the bit of the first three kinds that has the one of 0xf105 is sent that if its typing focus changes. The connection or app that has the typing focus after another was dropped is told so too, which Big Sur does not do.
