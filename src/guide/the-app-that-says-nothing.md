# The app that says nothing

Nothing is built yet except a server that only listens. On a Mac, Apple's WindowServer registers itself under the name `com.apple.windowserver.active`, and apps look up that name when they start. On Linux under Darling, you register your empty server under that same name, confirm that the registration succeeded, and wait for the first message to arrive. Then you start Big Sur's Calculator. It loads its libraries and sits there. It does not crash, it does not exit, and it sends nothing at all.

Why does Calculator not say a word to your server?

## A name in the directory

Before guessing what went wrong, look at what your server actually set up. On Linux, a local server usually opens a socket at a path on disk. Under Mach, your server listens on a message queue instead. That queue is a **port**: a message queue kept inside the kernel that processes use to pass messages.

Your server holds the only permission to read from that queue. That is a **receive right**: the sole right one process holds to take messages out of a port. Clients get the opposite permission, to write into the queue. That is a **send right**: a right that lets a process put messages into a port, and many processes can hold one for the same port at once.

A newly started app has no send right to your port yet, so it looks up `com.apple.windowserver.active` in the system's directory of service names. That string is a **bootstrap name**: the registered name a client looks up to get a send right to a service's port.

Your registration under `com.apple.windowserver.active` succeeded, which means the name now points to your port. Your server is waiting to pull the first message out of the queue.

Yet Calculator stays silent. You expected a burst of requests, or at least one opening message followed by a crash when your server failed to answer. Instead, the process stays alive in memory and your queue stays empty.

Your first suspicion falls on your own server. It is the only piece that is new. Maybe you registered the wrong name. Maybe you registered a port nobody outside your process can reach. From the receiving end, silence gives nothing away. An app that cannot find your server sends zero messages. An app that never looks for your server sends zero messages too.

```quiz
question = "Nothing arrived. Is Calculator failing to find your server, or not looking for it yet?"

[[choice]]
text = "It can't find your server."
why = "A fair guess, but Calculator hasn't looked up the name yet."

[[choice]]
text = "It isn't looking yet."
correct = true
why = "Something earlier is holding it up."
```

## Waiting for another service

Instead of tearing apart your server, you look at Calculator. The process is still alive but sends nothing, so its main thread is probably waiting somewhere. You sample its call stack to see where.

The stack is nowhere near SkyLight. Calculator's main thread is stopped inside `_LSApplicationCheckIn`, waiting for an answer from `launchservicesd`.

`launchservicesd` is another of Apple's background services, the one that keeps track of running apps. A Mac has it running. In your run on Darling, AppKit checks in with `launchservicesd` first, before it touches WindowServer at all. Without an answer, AppKit does not move on.

On Linux under Darling, you had started your own listening server, but you had not started `launchservicesd`. So Calculator loaded its libraries, tried to check in with `launchservicesd`, and sat waiting for an answer that never came. It never reached the code that looks up `com.apple.windowserver.active`.

That separates two problems that looked the same a minute ago. The silence is not the protocol's fault, and it has nothing to do with how you registered your port. It is a gap in your setup on Linux. On a Mac, `launchservicesd` is there to answer. Under Darling, this one missing service stopped the app before it ever reached your door.

## Skipping AppKit

You could start `launchservicesd` right now and let Calculator march through to your port. Before you bring in AppKit and the rest of the desktop machinery, though, you want to test one narrower claim: that your server really is reachable and that Apple's SkyLight can talk to it.

You build the smallest program that can reach you. It does not load AppKit, so it never calls `_LSApplicationCheckIn` and never waits for `launchservicesd`. It loads Apple's SkyLight directly and calls `SLSMainConnectionID`, which returns the number of the app's connection to WindowServer. The heart of the program is three statements of C, where `path` leads to Apple's SkyLight:

```c
void *image = dlopen(path, RTLD_NOW);
main_connection_id_fn main_connection_id =
    (main_connection_id_fn)dlsym(image, "SLSMainConnectionID");
int32_t cid = main_connection_id();
```

You run this tiny program on Linux under Darling while your server listens on `com.apple.windowserver.active`. There is no check-in with `launchservicesd` and no wait inside AppKit. The program loads SkyLight and calls `SLSMainConnectionID`. SkyLight looks up `com.apple.windowserver.active`, gets a send right to your port, and sends its first Mach message.

On your server, the wait ends. A message arrives on your port.

That settles your doubt. Your bootstrap name was right, your port is reachable, and Apple's SkyLight found you on the first try. The small client is now paused inside `SLSMainConnectionID`, waiting for an answer, while its first message sits in your queue.

**WindowServer is not the first service an app talks to. When an app is silent, find out what it is waiting for before you blame your own end.**

Your server can now be found, and one message is waiting in its queue. Calculator itself has to wait: there is no reason to bring it in until you can hold a conversation with the small client first.

You look down at what just landed in your queue. The message is 24 bytes long.

## Checkpoint

| Message | Action | What your server does |
| --- | --- | --- |
| Any message | Not answered yet | Listens under `com.apple.windowserver.active` and leaves the first message sitting in its queue. |

## What really happened

- Run on December 21, 2026, on Darling against Sugarplum's server.
- The small client ran first and connected; Calculator ran second, about an hour and a half later, and that is when it said nothing. The order is swapped here.
- Calculator's silence came from a mistake in our test setup, which had not started `launchservicesd` while reporting that it had.
- Sugarplum's server is a Linux process, and Linux has no Mach ports, so it receives messages through a small helper program.

## In the specification

- [Ports and ids](../reference/wire-rules.md#ports-and-ids)
- [Calculator under Darling, up to its first window](../appendix/evidence.md#calculator-under-darling-up-to-its-first-window)
