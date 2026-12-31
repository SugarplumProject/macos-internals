# Shared pages

Memory that the server hands out as memory entries and the client maps. Few fields are decoded: the ones below, and the two generations under [Window backing](sequences.md#window-backing). Our server makes each page zeroed and writes only the pointer's position and the refresh timing. The code is [`sugarplum_skylight_protocol_shmem`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_shmem/index.html).

{{pages}}

## Scoreboard

{{format Scoreboard}}

> **Our server:** makes one scoreboard for each relay, which all of the relay's clients map. It writes the position when it makes the page and whenever the pointer has moved, before it wakes a client for the move. [Menu tracking](../../desktop/menu-tracking.md#whether-a-click-leaves-a-menu-open) says what goes wrong without that. The other fields are 0.

## Event source

{{format EventSource}}

> **Our server:** makes an event source page for each process. The buttons are 0.

## Display state

{{format DisplayState}}

## Display info

{{format DisplayInfo}}

## Callbacks

{{format Callbacks}}

## Realtime display info

{{format RealtimeDisplayInfo}}

## Realtime display data

{{format RealtimeDisplayData}}

> **Our server:** makes one page for each process, valid from the start. It has the timing of [DisplayGetRefreshTiming](../displays-and-spaces/displays.md#displaygetrefreshtiming), which never changes, and headrooms of 0.
