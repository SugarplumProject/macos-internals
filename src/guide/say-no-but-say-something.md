# Say no, but say something

Your server just answered `GetSessionPort`, and the small client is already talking on the new session port. A second message is sitting in the queue, and it asks for a routine you have never implemented. More will follow. You have the Mac recording, so you can see what Apple's server answered for some of them. For others, the reply needs live memory or server state you have not built yet. Still, the small client only called `SLSMainConnectionID`, and it is waiting to connect.

How much of what a client says do you have to understand?

## Three answers and three refusals

You look up the second message's id in Apple's table: [`GetCoreGraphicsServerVersion`](../reference/connections/handshake.md#getcoregraphicsserverversion). In the Mac recording, Apple's server always answered with the session port again, then `600`, `0` and a single byte `1`. By the routine's name, `600` is probably the version. The `0` and the `1` are unknown. You copy those three values with your own session port in the descriptor. The client goes on.

Next comes [`GetEventShmem`](../reference/events/receiving.md#geteventshmem) on the session port. By its name, it probably wants shared memory for events. You have none set up, and you cannot copy live memory out of a recording. So you refuse: a 36-byte reply containing a header and an error code, `-303`. That code is **`MIG_BAD_ID`**: the refusal meaning "no such routine", named after MIG, the Mach tool that generates this kind of message code.

The client does not quit. It moves on and sends [`NewConnectionPort`](../reference/connections/handshake.md#newconnectionport) on the session port.

You make a fresh port for this one client and keep its receive right. That per-client port is a **connection port**: a port the server creates for one client, where that client sends most of its later requests. You also pick a number for this client, `65538`. That number is a **connection id**: an integer handle the server assigns to a client's connection. You reply with a send right to the connection port and the number `65538`. The client uses both.

On the new connection port, two more requests arrive: [`SetProcessNotifyInterests`](../reference/connections/processes.md#setprocessnotifyinterests) and [`GetDevices`](../reference/events/receiving.md#getdevices). You refuse both with the same 36-byte `MIG_BAD_ID` reply.

`SLSMainConnectionID` returns `65538`. The small client then asks SkyLight which process is behind connection `65538`. That sends you one more request, [`ConnectionGetPIDAndVersion`](../reference/connections/handshake.md#connectiongetpidandversion). You answer it, and the client gets its own process id back.

Six requests to connect: three answered and three refused. In our run on Darling, it took about 35 milliseconds from the first message to the last refusal.

```mermaid
sequenceDiagram
    participant Client as Small client
    participant Service as Service port
    participant Session as Session port
    participant Conn as Connection port

    Client->>Service: GetSessionPort
    Service-->>Client: Answered (session port)
    Client->>Session: GetCoreGraphicsServerVersion
    Session-->>Client: Answered (copied values)
    Client->>Session: GetEventShmem
    Session-->>Client: Refused (MIG_BAD_ID)
    Client->>Session: NewConnectionPort
    Session-->>Client: Answered (connection port, 65538)
    Client->>Conn: SetProcessNotifyInterests
    Conn-->>Client: Refused (MIG_BAD_ID)
    Client->>Conn: GetDevices
    Conn-->>Client: Refused (MIG_BAD_ID)
```

## Silence is not a refusal

Now you check the three refused routines in the Mac recording to learn the right answers. When you look at `SetProcessNotifyInterests`, the request appears again and again, and there is never a reply after it.

That looks straightforward. This is a recording of Apple's own server, so `SetProcessNotifyInterests` must want no reply. You stop answering it and run the small client again.

```quiz
question = "You stop answering that one message. Does the client still get its connection?"

[[choice]]
text = "Yes, like before."
why = "That is what the recording suggests, but it isn't what happens."

[[choice]]
text = "No."
correct = true
why = "It gets as far as this message and no further."
```

The client hangs, and `SLSMainConnectionID` does not return. In our run on Darling, the test program waited until its time limit of about a minute ran out and gave up.

You look at the `SetProcessNotifyInterests` message itself. In every recorded request on a Mac, and in your run on Darling, its header names a reply port. A message that wants no answer leaves the reply port blank. That is a **one-way request**: a message whose header names no reply port, where the sender does not wait for a reply, and this protocol does have such messages. `SetProcessNotifyInterests` is not one of them. Apple's server does answer it; the tool that made the recording simply misses the replies of this routine.

You put the `MIG_BAD_ID` refusal back in place. The client connects again.

## What the handshake leaves behind

Before moving on, you check two details from `NewConnectionPort` and one question about how a connection ends.

First, what did `NewConnectionPort` carry? Mainly two things: a send right to a port of the client's own, and the program's bundle identifier, which is empty for the small client. You do not need the client's port yet, so you put it aside; chapter 7 needs it.

Second, what is the connection id? You compare your reply with Apple's in the Mac recording. In Apple's reply, the same number stands in two places: inside the port descriptor, and as the connection id right after it (`0xf93f` in one recorded reply). For Apple's server, the connection id is its own number for the connection port. Yours was made up, and the client did not mind. So the number probably does not have to be a port's. We never tried `0`, which our test program takes to mean no connection.

Then the small client quits. It sends no goodbye message. How do you know the connection is gone?

The kernel keeps track of the send rights to your connection port. When the client exits, the kernel destroys its rights. When nobody holds a send right to that port any more, the kernel can send your server a message to say so. It goes to another port of yours, which you name when you ask for it. That message is a **no-senders notification**: a message the kernel sends, on request, when the last send right to a port disappears.

You make a port for these messages and ask the kernel for a no-senders notification about the connection port. When the small client quits on Darling, the notification arrives, and your server closes the connection.

One trap is worth knowing, seen on a Mac. Ask for the notification before you have handed out the first send right, and it can fire at once, because there are no senders yet. The request takes a count that says when to start watching: pass one more than the number of send rights made so far, and it waits until a sender has existed and left.

**If a message names a reply port, send something there. A refusal is an answer, and often enough. Silence can stop the app for good.**

A client can now connect, learn its number, and leave, and you notice each.

Now you start `launchservicesd` and then Calculator. It connects like the small client did and goes on, all the way to asking for a window. On the way, though, it asks you the same question over and over.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `GetSessionPort` | Answers | Replies with a send right to your session port. |
| `GetCoreGraphicsServerVersion` | Copies | Replies with your session port, then the recorded values `600`, `0` and `1`. |
| `GetEventShmem` | Refuses | Replies with a 36-byte `MIG_BAD_ID` (`-303`) error. |
| `NewConnectionPort` | Answers | Creates a connection port, picks a connection id (`65538` for this client), and replies with both. Keeps the client's port for later. |
| `SetProcessNotifyInterests` | Refuses | Replies with a 36-byte `MIG_BAD_ID` (`-303`) error. |
| `GetDevices` | Refuses | Replies with a 36-byte `MIG_BAD_ID` (`-303`) error. |
| `ConnectionGetPIDAndVersion` | Answers | Replies with the process id of the client behind the connection id. |

## What really happened

- Both runs were on December 21, 2026, on Darling, with the small client against Sugarplum's server. First came the run with the three `MIG_BAD_ID` refusals, which did no harm.
- About an hour and a half later we really did read the missing reply in the Mac recording as silence, stopped answering `SetProcessNotifyInterests`, and watched the client hang. By then Sugarplum's server answered more of the messages than the story shows, and the fix was a plain success reply, not a refusal. That a refusal is enough comes from the first run.
- That Apple's server answers `SetProcessNotifyInterests` comes from reading its binary and from the reply port in every recorded request. The recording itself shows no reply.
- Saying that silence can stop the client for good is our reading: the test program gave up after about a minute, and nothing we have seen suggests the client ever moves on without a reply.
- We hit the trap with the no-senders notification in an offline test of our helper program on a Mac, not on Big Sur.
- The requests have no field for the sender's process id. The kernel can add it to a message on receipt, and our helper program passes it on to Sugarplum's server.

## In the specification

- [`GetSessionPort`](../reference/connections/handshake.md#getsessionport)
- [`GetCoreGraphicsServerVersion`](../reference/connections/handshake.md#getcoregraphicsserverversion)
- [`GetEventShmem`](../reference/events/receiving.md#geteventshmem)
- [`NewConnectionPort`](../reference/connections/handshake.md#newconnectionport)
- [`ConnectionGetPIDAndVersion`](../reference/connections/handshake.md#connectiongetpidandversion)
- [`SetProcessNotifyInterests`](../reference/connections/processes.md#setprocessnotifyinterests)
- [`GetDevices`](../reference/events/receiving.md#getdevices)
- [Replies and errors](../reference/wire-rules.md#replies-and-errors)
