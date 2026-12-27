# Asked sixteen times

You start `launchservicesd`, then launch Big Sur's Calculator on Linux under Darling. Without `launchservicesd`, AppKit waits to check in and sends your server nothing at all. With it running, Calculator walks through the same handshake the small client used, runs through a burst of set-up calls, and gets all the way to asking for a window. When you read the list of messages it sent along the way, most routines appear once or a few times. One routine on the session port, [`GetDisplaySystemState`](../reference/displays-and-spaces/displays.md#getdisplaysystemstate), appears sixteen times, and the first four arrive within 10 milliseconds.

You answered every single time, so why does Calculator keep asking?

## An answer that says nothing

First you check what your server sent back. By its name, `GetDisplaySystemState` wants the state of the displays. You had no idea what that state looks like, so you replied with a well-formed message containing no bytes at all. Calculator took that empty reply without complaint and went on. Nothing refused it, and nothing hung. After the small client's handshake, an accepted reply looked good enough.

Sixteen calls for the same thing say otherwise. You inspect the request itself. It is 40 bytes long, and its only argument is a 64-bit integer.

Then you check the Mac recording to see what programs on a Mac put in that argument. In a few requests, probably the first of each program, those eight bytes are zero:

```text
00 00 00 00 00 00 00 00
```

In all the others, the value is eight:

```text
08 00 00 00 00 00 00 00
```

Next you look at what Apple's server sends back in the Mac recording. When the request carries `0`, Apple's server replies with 2,534 bytes of [display state](../reference/displays-and-spaces/displays.md#display-state). When the request carries `8`, Apple's server replies with nothing at all: an empty reply, the same size as yours.

```quiz
question = "Apple's server also sends an empty reply most of the time. Why does yours not work?"

[[choice]]
text = "Yours has the wrong size."
why = "It has the same size as Apple's empty reply."

[[choice]]
text = "It asked with 0, and it has nothing to keep."
correct = true
why = "An empty reply tells it to keep what it has."

[[choice]]
text = "It came too late."
why = "It came at once, every time."
```

That 64-bit integer is a **seed**: a number that changes whenever the server's state changes, which a client sends back to check whether its own copy is still current. Zero means "I have none." When Apple's server sees a matching seed, it sends an empty reply, and SkyLight keeps the copy it already holds. A client that never received a display state has nothing to keep and nothing else to send, so each time it needs display information it asks again.

## Sending bytes outside the message

If Calculator needs a real display state, you have to send those 2,534 bytes. You look at Apple's full reply in the Mac recording to see where they sit.

They are not packed inline inside the message body. Instead, the reply is a complex message carrying a 16-byte descriptor for memory, which gives an address and a byte count. When the message crosses over, the kernel places that memory into the client's process. That mechanism is **out-of-line memory**: a block of bytes passed through a descriptor in a Mach message rather than copied inside the message body itself. When Apple's server sends an empty reply, that same descriptor carries address `0` and size `0`.

You cannot read the 2,534 bytes yet, and you do not have to. Just as with `GetCoreGraphicsServerVersion`, you can replay the recorded bytes from a Mac. Inside those 2,534 bytes sits seed `8`. You change your server so that when `GetDisplaySystemState` arrives with `0`, it replies with the 2,534 recorded bytes out of line. Whenever a later request arrives carrying `8`, your server replies with the empty out-of-line descriptor, address `0` and size `0`.

```mermaid
sequenceDiagram
    participant App as Calculator
    participant Session as Session port

    App->>Session: GetDisplaySystemState (seed 0)
    Session-->>App: Full state, 2,534 bytes out of line (seed 8)
    App->>Session: GetDisplaySystemState (seed 8)
    Session-->>App: Empty reply (size 0)
    App->>Session: GetDisplaySystemState (seed 8)
    Session-->>App: Empty reply (size 0)
```

You start Calculator again under Darling and watch the log. Your server sends one full reply, then 45 empty ones: 46 requests in a single run.

Wait. Calculator asked more often than before, not less. Before, it called sixteen times; now it calls forty-six. That turns out to be fine. Asking is cheap when the server checks one number and answers with an empty descriptor, and in the Mac recording programs ask all the time too, getting an empty reply every time they send seed `8`.

## Two debts left behind

Replaying the recorded display state gets you moving, but it leaves two debts on your desk.

First, those 2,534 bytes describe the screen where the Mac recording was made: 1280 by 800 points. Your own screen had better match that size, or Calculator will lay itself out for a screen you do not have. Reading Apple's binary shows a second number inside the display state as well: another seed, with the value `4`, which changes when the displays do. You write `4` down. It comes back in chapter 6.

Second, display state is not the only data Calculator asks for during start-up. Earlier, the small client called [`GetEventShmem`](../reference/events/receiving.md#geteventshmem) and took a refusal. Calculator sends both `GetEventShmem` and [`GetDisplayShmem`](../reference/displays-and-spaces/displays.md#getdisplayshmem) on the session port. Unlike `GetDisplaySystemState`, these do not return a one-off copy of bytes. They return port descriptors for memory that the server owns and the app maps and keeps reading. Each block handed out this way is a **shared page**: a page of memory mapped into both the server and the client, where the client can read state directly without sending another message.

You do not know what goes into most of those [shared pages](../reference/formats/shared-pages.md) yet. So you stopped refusing `GetEventShmem` before you started Calculator, and hand out pages full of zeros for both requests. Nothing complains. With every shared page zeroed, Calculator finishes its set-up and asks for a window.

**An empty reply can be a real answer. Here it means "what you have is still right", and that is only true for someone who has something.**

Calculator now knows the screen and gets all the way to asking for a window.

That request is `CreateWindow`, on the connection port. You have been waiting for this one. You make a window, send back an answer, and a quarter of a second later Calculator is gone.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `GetDisplaySystemState` | Copies / Answers | Copies the recorded 2,534-byte display state out of line for seed `0`; answers with an empty out-of-line reply when the seed matches `8`. |
| `GetEventShmem` | Answers | Replies with port descriptors to zero-filled shared pages. |
| `GetDisplayShmem` | Answers | Replies with port descriptors to zero-filled shared pages. |

## What really happened

- Both runs were on December 21, 2026, on Darling, twenty-one minutes apart.
- In the first run, Sugarplum's server answered `GetDisplaySystemState` with an empty state sixteen times, then refused `CreateWindow`; Calculator was gone 43 milliseconds later. The log does not show which seed those sixteen requests carried.
- In the second run, Sugarplum's server replayed the recorded display state. We could not read its layout at first; since then we have decoded it, and Sugarplum's server now builds its own state.
- Why the second run asked 46 times instead of 16 is only partly understood, and nothing visible was recorded about what Calculator did without a display state beyond asking again.

## In the specification

- [`GetDisplaySystemState`](../reference/displays-and-spaces/displays.md#getdisplaysystemstate)
- [Display state](../reference/displays-and-spaces/displays.md#display-state)
- [`GetDisplayShmem`](../reference/displays-and-spaces/displays.md#getdisplayshmem)
- [`GetEventShmem`](../reference/events/receiving.md#geteventshmem)
- [Shared pages](../reference/formats/shared-pages.md)
