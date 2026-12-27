# Twenty-four bytes

The small client's first message is sitting in your queue, and it is 24 bytes long. You print the bytes and lay them next to the first message a new client sends in the Mac recording of Apple's real WindowServer. They have the same size and the same kind. On a Mac, that opening request looks like this:

```text
12 11 00 00  18 00 00 00  3b a1 00 00  03 ba 00 00
00 00 00 00  52 71 00 00
```

Six groups of four bytes, and nothing after them. The small client is paused inside `SLSMainConnectionID`, waiting for whatever comes back.

What does this message want, and how do you answer it?

## Six numbers, and one routine

Read those 24 bytes as little-endian 32-bit numbers, and you get six words: `0x00001112`, `0x18`, `0xa13b`, `0xba03`, `0`, and `0x7152`. There is nothing after them. Those six words are a **message header**: the fixed 24-byte block at the start of every Mach message that holds its flags, size, ports and kind.

You read what you can straight off the numbers. The first word holds header flags; leave it aside for a moment. The second word is `0x18`, or 24 in decimal: the size of the message in bytes. The fifth word is `0` here.

The last word is `0x7152`, which is `29010` in decimal. It says which routine the client wants. That number is the **message id**: the integer at the end of the header that identifies which operation a message requests or answers.

The message itself carries no name for `29010`, only the number. To turn it into a name, you check Apple's binary, which holds a table of WindowServer's routines and their ids. Next to `29010` sits [`GetSessionPort`](../reference/connections/handshake.md#getsessionport). By its name, the client probably wants a port for a session.

That leaves the two middle words, `0xa13b` and `0xba03`. Both are port numbers, and you need to know which one to answer to. As the server receives a Mach message, the third word (`0xa13b` in the Mac recording) is the port where the client waits for the reply. That is the **reply port**: the port named in a request's header where the server sends its answer. The fourth word (`0xba03` here) is the port the message arrived on, the server's own listening port.

In the small client's request on Darling, those two slots hold numbers from your own process instead: one for the client's reply port and one for your service port.

## Reading Apple's answer

Now you know what the small client wants: a session port. You do not have one yet; you only hold the service port registered under `com.apple.windowserver.active`. So you ask the kernel for a second port of your own, for the session, keeping its receive right. What the client will get is a send right to that session port.

To see how Apple's WindowServer answers `GetSessionPort`, you look at the reply in the Mac recording. Here are the 40 bytes Apple's server hands to the kernel:

```text
12 00 00 80  28 00 00 00  3b a1 00 00  00 00 00 00
00 00 00 00  b6 71 00 00  01 00 00 00  03 1c 00 00
00 00 00 00  00 00 14 00
```

The first 24 bytes are another message header. The second word is `0x28`, 40 bytes. The third word is `0xa13b`, the request's reply port, now used as the destination. The fourth and fifth words are both `0`. The sixth word is `0x71b6`, or `29110` in decimal: the request's id, `29010`, plus `100`. Across this protocol, a reply's message id is the request's id plus 100.

One bit in the first word is new: its top bit is set. That bit tells the kernel this message carries something besides plain bytes.

Sixteen bytes follow the header. First comes a 4-byte count, `1`, saying that one item follows. Then come 12 bytes: `03 1c 00 00  00 00 00 00  00 00 14 00`. Those 12 bytes are a **port descriptor**: a structured record after the header that tells the kernel which port right to hand over with the message.

Look at the first four bytes of that descriptor: `03 1c 00 00`, which is `0x1c03` in little-endian. Look one message further in the Mac recording, and the very next request arrives on port `0x1c03`. So `0x1c03` is the number of Apple's session port, inside Apple's WindowServer.

At first glance, this looks straightforward. You have Apple's exact 40-byte reply right in front of you. A port looks like a number, and there the number sits inside the descriptor. It is tempting to treat those bytes as an answer you can simply copy and send.

```quiz
question = "Could you send Apple's 40 bytes as your reply, unchanged?"

[[choice]]
text = "Yes, they are a correct reply."
why = "They were, on that Mac. But the port number in them means something only inside Apple's server."

[[choice]]
text = "No, one part of them would be wrong."
correct = true
why = "The port number in them means something only inside Apple's server."
```

## Two numbers for one port

`0x1c03` is not a system-wide address. It is the name of a port inside Apple's WindowServer, on that Mac, on that day. Every process has its own private table of port numbers, much like file descriptors in Unix. Inside your server on Linux under Darling, `0x1c03` names nothing at all, or names some unrelated port.

So you build the same 40-byte shape, put your client's reply port in the header, and put your own session port's number into the port descriptor. In our run on Darling, that number was `0x1103`. You keep the byte `14` near the end of the descriptor: it tells the kernel to make a send right from your receive right.

When you hand that message to the kernel, the kernel does the translation. It looks up `0x1103` in your server's port table, creates a send right to that kernel queue, installs the right in the small client's process, and writes the client's own number for it into the message before delivering it. The client never sees `0x1103`, and your server never sees the number the client receives.

```mermaid
flowchart LR
    subgraph client["Small client"]
        C["its own number, send right"]
    end
    subgraph kernel["Kernel"]
        P["Session port"]
    end
    subgraph server["Your server"]
        S["0x1103, receive right"]
    end
    C -->|puts messages in| P
    P -->|takes messages out| S
```

You send the 40-byte reply to the reply port and listen on both of your ports: the original service port and your new session port.

The small client takes the reply. Its next message arrives not on the service port registered under `com.apple.windowserver.active`, but on your session port. That is the proof that it worked. The client now holds a send right to a port it never looked up by name, and is already sending requests there.

**A port cannot be sent as a number. A port's number means something only inside one process. You hand the kernel a right, and the kernel gives the other side a number of its own.**

The small client now has your session port and uses it. Your server has answered one routine, `GetSessionPort`.

A second message is already there, on the new port, and you have no idea what a good answer to it looks like.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| `GetSessionPort` | Answers | Replies on the reply port with a 40-byte message carrying a send right to your session port. |

## What really happened

- The 24-byte request and 40-byte reply come from a recording of a real WindowServer on a Mac in December 2026.
- On Darling on December 21, 2026, the small client also sent a 24-byte request with id `29010` to Sugarplum's server, and the session port's number in that run was `0x1103`.
- We wrote the reply correctly on the first try, so there was no failed attempt to recount here.
- In a few recorded cases on a Mac, Apple's server refused `GetSessionPort`; we do not know why.

## In the specification

- [Message layout](../reference/wire-rules.md#message-layout)
- [GetSessionPort](../reference/connections/handshake.md#getsessionport)
