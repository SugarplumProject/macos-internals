# A knock with no message

Calculator is on the screen now on Linux, running under Darling, with `0` in its display. You move the pointer over the `2` and click. Nothing changes, and the `0` stays where it is. That much makes sense: so far, your server has only ever answered requests that Calculator sent first, and nothing in your code tells the app that there was a click. For the first time, your server has to speak first and let the app know something happened.

How do you tell an app that something happened, when it is always the app that asks?

## An empty knock at the door

First, you need a port where the app holds the receive right. Every request so far has traveled from Calculator to ports your server created. You already have what you need, though. Back in chapter 3, when Calculator opened its connection with [`NewConnectionPort`](../reference/connections/handshake.md#newconnectionport), it passed along a send right to a port of its own, and you put it aside. Apple's server sends to that port. It is the **event port**: the client-owned port handed over at connection setup where the server can send messages to the app.

Because the requests and replies so far carried their content with them, you expect to find clicks and pointer moves traveling to the event port. You open the Mac recording to see what Apple's server actually sends there.

Here is the message Apple's server sent most often on its own in that recording, byte for byte as it handed it to the kernel:

```text
13 00 13 00  18 00 00 00  03 4b 01 00  00 00 00 00
03 0a 00 00  00 00 00 00
```

Count the bytes: 24. That is a message header and nothing else. The second word, `0x18`, is the 24-byte size. The fourth word, the reply port, is `0`. The last word, the message id, is `0`. The fifth word is a **voucher**, a port that can carry extra information about the sender's work; your own server leaves it `0`. There is no body, no button, and no coordinates. The message Apple's server sent most often on its own says nothing at all.

```quiz
question = "The message has an id of 0 and no content. What is it good for?"

[[choice]]
text = "It carries the click in its header."
why = "The header holds only flags, a size, ports and the id."

[[choice]]
text = "It is a test whether the app is alive."
why = "Nothing we have seen treats it like that."

[[choice]]
text = "It tells the app to come and ask."
correct = true
why = "The app then sends a request, and the events are in the reply."
```

In the Mac recording, watch what the app does right after that bare message lands on its event port. It sends [`GetPortStreamOutofline`](../reference/events/receiving.md#getportstreamoutofline) on its connection port. The server's reply carries the input records in out-of-line memory.

That bare 24-byte message is simply a knock, a **wakeup**: a header-only, id-0 message sent to the event port that prompts the app to fetch queued input. You add a queue for each connection in your server. Whenever something happens, you append a record to that queue and send a [wakeup](../reference/formats/events.md#wakeup) to the event port. When the app calls `GetPortStreamOutofline`, you hand back everything sitting in the queue.

One habit stands out as soon as you watch Calculator run on Darling: for every knock, the app comes twice. The first fetch empties the queue; the second finds nothing left and gets an empty reply. We do not know why it fetches twice.

```mermaid
sequenceDiagram
    participant App as Calculator
    participant Server as Your server

    Note over Server: Button down queued
    Server->>App: Wakeup (event port)
    App->>Server: GetPortStreamOutofline
    Server-->>App: Out-of-line reply with event
    App->>Server: GetPortStreamOutofline
    Server-->>App: Empty reply
```

## Two numbers backwards in the stream

Now you need to pack the bytes inside that out-of-line reply. What `GetPortStreamOutofline` returns is an **event stream**: a sequence of little-endian records, holding input records and connection notifications, delivered one after another. One input record in that stream is an **event**: a list of fields, each starting with a numeric key followed by its values.

You take one mouse [event](../reference/formats/events.md#event-stream) from the Mac recording and look at the two fields that carry where the pointer was:

```text
38 c0 02 00  44 20 00 00  43 c8 00 00
39 c0 02 00  44 02 80 00  43 ad 00 00
```

Read the first four bytes, `38 c0 02 00`, in little-endian order like every integer so far. The low bits name field `56` (`0x38`), and the upper bits say two values follow. You try reading the two 4-byte values right after it, `44 20 00 00` and `43 c8 00 00`, as little-endian floating-point numbers too. Both come out so small that they are nearly zero.

Turn the four bytes of each value round and read them big-endian instead. `0x44200000` is `640`, and `0x43c80000` is `400`: the exact middle of a 1280 by 800 screen. The floating-point values inside an event are big-endian, sitting in the middle of little-endian keys and headers. Nobody has told us why.

Check the second line the same way. Its little-endian key `39 c0 02 00` is field `57`, also two values. Turn `44 02 80 00` and `43 ad 00 00` round and you get `522` and `346`. That is the same point, counted from the window's top-left corner. This recorded event hit window `63`, the same window moved to `(118, 54)` in chapter 6's bytes: `640 - 118` is `522`, and `400 - 54` is `346`. Both desktop coordinates and window coordinates from chapter 6 travel together in the event.

## Two plus three, and a puzzle

You wire up the queue, encode mouse events with big-endian coordinates, and run Calculator again under Darling. Then you click `2`, `+`, `3`, and `=`.

Each click queues three events: the pointer moved, button down, and button up. That is three knocks for every click, plus one knock beforehand to tell Calculator it is now the active app: thirteen knocks in all.

The display shows `5`. Checking the log, the first new picture arrived 17 milliseconds after the button went down on the `2`.

Then you look at when the last picture, the `5`, actually appeared. It came two seconds after the click on `=`. The answer is right, and it is late.

**The server does not send events. It knocks, with an empty message, and the app comes and fetches what is there.**

Calculator can now be used with the mouse, and clicking `2`, `+`, `3`, `=` puts `5` in the display.

Some clicks take one second or two before anything changes, though, and the answer is still right.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| Wakeup | Sends | Sends a 24-byte header-only message with id `0` (and `0` in the fifth word) to the event port when input is queued. |
| `GetPortStreamOutofline` | Answers | Replies out of line with everything in the queue, or an empty stream when nothing is left. |

## What really happened

- This run was in the evening of December 21, 2026, on Darling, less than an hour after we began decoding the recorded event streams.
- Because we read the stream format from the Mac recording before sending a single event, nobody actually guessed the byte order wrong in code. The clicks came from a test program rather than a hand on a mouse.
- Sugarplum's wakeup puts `0` in the fifth word instead of Apple's voucher, and Calculator did not mind. In this run it sent one wakeup for every event. Today it sends none while an earlier one is still waiting to be answered with a fetch.
- The two-second delay was already present in that first working run; we fixed it two days later. Why Calculator calls `GetPortStreamOutofline` twice per wakeup, and why the floats in the stream are big-endian, remain unknown.

## In the specification

- [Wakeup](../reference/formats/events.md#wakeup)
- [Event stream](../reference/formats/events.md#event-stream)
- [`GetPortStreamOutofline`](../reference/events/receiving.md#getportstreamoutofline)
- [`NewConnectionPort`](../reference/connections/handshake.md#newconnectionport)
