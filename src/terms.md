# Terms

The words that the guide and the reference share. Each has one meaning in the whole book. The guide explains a word where the story first needs it, so you can skip this page and come back when a word is unclear.

This page only says what the words mean. How we know the facts behind them is in the pages it links to. The names of the types in the messages, such as `WindowId`, are in [Types](reference/types.md), and the marks such as 🍎 in [Marks and conventions](reference/reading.md).

## The programs

WindowServer
: The macOS process that keeps the list of windows, and tells apps about input. Apps talk to it in Mach messages.

SkyLight
: Apple's private framework that builds and sends those messages, inside the app. Apple's server code is in the same framework.

AppKit
: Apple's public framework for windows, buttons and menus. It uses SkyLight.

Client
: A process that sends requests to WindowServer. Most are apps, but the Dock and small helper programs are clients too.

Server
: The process that answers them: Apple's WindowServer, or one that takes its place. "Our server" is always the one of [Sugarplum](https://github.com/SugarplumProject/sugarplum), which runs the macOS UI on Linux using Darling.

Relay
: The helper program that receives Mach messages for our server, which is a Linux process and has no Mach ports. It is not part of the protocol.

Darling
: A layer that runs macOS programs on Linux. Our own runs use it.

HIToolbox
: The framework inside an app that runs its menus. It asks LaunchServices whether the app is in front.

LaunchServices
: The system's list of running apps, which also says which one is in front. An app believes it, not WindowServer. See [Two apps](guide/two-apps.md).

`launchservicesd`
: Apple's service that keeps that list. [The app that says nothing](guide/the-app-that-says-nothing.md) shows what happens without it.

## Mach

Port
: A message queue inside the kernel. A process knows a port by a number of its own, the port's **name**, which means nothing in another process.

Receive right
: The right to take messages out of a port. Only one process has it at a time.

Send right
: The right to put messages into a port. Many processes can have one for the same port.

Bootstrap name
: The name a service is registered under. A client looks it up to get a send right to the service. WindowServer's is `com.apple.windowserver.active`.

Message header
: The first 24 bytes of every message: flags, size, ports and message id. See [Message layout](reference/wire-rules.md#message-layout).

Message id
: The number in the header that says which routine a request is for. A reply has the request's id plus 100.

Reply port
: The port that a request names for its answer.

One-way request
: A request that names no reply port, so it gets no reply message. The sender may still wait for something else, as in [The missing second](guide/the-missing-second.md).

Descriptor
: A record after the header for something that plain bytes can't carry. A **port descriptor** hands over a port right, and an **out-of-line descriptor** hands over memory. A message with descriptors is called **complex**.

Out-of-line memory
: Data that travels beside the message instead of in it. The kernel puts it into the receiver's memory.

Disposition
: The number in a port descriptor that says which right is handed over, and what the sender does with its own: move it, copy it, or make a new one.

Semaphore
: A counter in the kernel that a thread can sleep on until another thread signals it. A right to one can be sent in a message, like a right to a port.

No-senders notification
: A message that the kernel sends, on request, when nobody has a send right to a port any more. This is how a server learns that a client is gone.

Trailer
: Data that the kernel adds after a message when it is received. The sizes in this book leave it out.

Voucher
: A port in the header that can carry extra information about the sender's work. It is 0 in every recorded request. Apple's wakeups carry one.

Audit token
: The kernel's statement of which process sent a message. A receiver can ask for it, and it comes in the trailer.

## Requests and replies

Routine
: One operation that a client can ask for, with a name and an id. All of them are in [Routines by id](reference/routines-by-id.md).

MIG
: The Mach Interface Generator, a tool that writes the code for sending and receiving such messages. Apple's code for this protocol comes from it.

Stub
: The code that MIG writes for one routine. The client's stub builds the request, and the server's checks it before anything else happens.

Subsystem
: A group of routines whose ids follow each other. Each is [served on one kind of port](reference/wire-rules.md#ports-and-ids).

NDR record
: Eight bytes before the arguments that say how numbers are written. They are always the same here.

Status
: The number in a reply that says whether the request worked. 0 is success. The others are in [Replies and errors](reference/wire-rules.md#replies-and-errors).

`MIG_BAD_ID`
: The status -303, "no such routine". Our server also gives it for a routine it does not know yet.

## Talking to WindowServer

Service port
: The port behind the bootstrap name. A client's first request goes there.

Session port
: The port for requests that are not made on a connection, such as the one that opens a connection. A client gets it from [`GetSessionPort`](reference/connections/handshake.md#getsessionport).

Connection
: One client's link to the server. The server keeps what belongs to it, such as windows, and lets it go when the client is gone.

Connection port
: The port that the server makes for one connection. It gets most of that client's requests, and it is how the server knows whose they are.

Connection id
: The number that names a connection in messages. In Apple's server it is the name of the connection port. See [`NewConnectionPort`](reference/connections/handshake.md#newconnectionport).

Event port
: The client's own port that the server sends wakeups to.

Wakeup
: An empty message that tells the client to fetch its events and notifications. See [Wakeup](reference/formats/events.md#wakeup).

Event stream
: What the client then fetches: events and notifications, one after another. See [Event stream](reference/formats/events.md#event-stream).

Event
: A record of input, such as a click or a key press.

Key code
: The number of a key's place on the keyboard, whatever is printed on it.

Keyboard layout
: A table from key codes to characters. The app chooses it and sends the server a copy, with [`SetKeyTranslationTable`](reference/events/keyboard.md#setkeytranslationtable).

Dead key
: A key that types nothing yet and changes the next one, such as Option-E before E for é.

Notification
: A record that says something changed. A client chooses the kinds it wants. The no-senders notification is something else: that one comes from the kernel.

Shared page
: Memory that the server and its clients both map, so that a client can read a value without asking. See [Shared pages](reference/formats/shared-pages.md#shared-pages).

Scoreboard
: The shared page with the pointer's position, among other things.

Seed
: A number that changes when something else does. Comparing two of them shows whether what a client knows is out of date.

## Windows and the screen

Backing
: The memory with a window's pixels.

Image window
: A window that is never on the screen and only holds a picture for the server, such as an app's menu bar. See [`SetMenuBars`](reference/displays-and-spaces/menu-bar.md#setmenubars).

Region
: An area made of rectangles. See [Regions](reference/formats/data.md#region).

Window id
: The number that names a window in messages. Its type is `WindowId`, in [Types](reference/types.md).

Shape
: The region that a window covers, in window coordinates.

Window coordinates
: Positions in points, counted from the window's top left corner.

Desktop coordinates
: Positions in points, counted from the top left corner of the main display.

Ordering in
: Putting a window on the screen, at a place among the others. A new window is not on the screen before that.

Structural region
: An area of a window that the server knows about. A **tracking region** is one kind. See [Structural and tracking regions](reference/events/regions.md).

Surface
: Another picture that belongs to a window, besides its backing. See [Surfaces](reference/windows/surfaces.md).

Layer
: A rectangle with content, such as a button. An app's picture is a tree of them.

Layer context
: What connects a tree of layers to the place where it is shown. A window or a surface can show one.

Render server
: The service that turns the layers of all apps into pixels. On a Mac it is in WindowServer too, under a name of its own and with messages of its own.

Level
: The number that sorts windows into groups. Every window of a higher level is in front of those of a lower one.

Tags
: Properties of a window that are on or off, one bit each.

Transaction
: A list of operations on windows that the server applies as one step. See [`TransactionCommitAsync`](reference/windows/ordering.md#transactioncommitasync).

Holding back updates
: Keeping window changes off the screen until the app says that the batch is done. The meaning comes from the names of the two routines that do it.

Space
: One of the desktops that a user can switch between. A full-screen app has one of its own, and so do some parts of the system. See [Spaces](reference/displays-and-spaces/spaces.md).

Front process
: The app that is active. Its menus are usually in the menu bar.

Activation
: An app becoming the front process. The server tells the app in an event.

Universal owner
: The one connection in a session that may change the windows of others. In our recording it is the Dock's. See [`SetUniversalOwner`](reference/connections/state.md#setuniversalowner).

Key focus
: Where key presses go. Usually that is the front process, but another can [take the keys](reference/formats/events.md#key-focus-events).

Status item
: A small item at the right of the menu bar, such as the clock.

## Around WindowServer

Preferences
: The stored settings of an app or a framework, one file for each domain, such as `com.apple.HIToolbox`. See [Preferences and the sandbox](desktop/preferences.md).

Sandbox check
: A question to the system whether a process may do something, such as read a setting. See [Every keyboard is American](guide/every-keyboard-is-american.md).

Launch event
: The first Apple event that an app gets, `aevt/oapp`. See [Launch events](desktop/starting-an-app.md#launch-events).

Saved state
: What AppKit writes down about an app's windows, to open them again at the next start. See [The window that never came back](guide/the-window-that-never-came-back.md).

Key repeat delay
: How long a key is held before it repeats. Open panels also use it to decide which typed letters belong together. See [Only the last letter counts](guide/only-the-last-letter-counts.md).

Accent color
: The highlight color of active controls, such as the default button. See [Accent-colored controls](desktop/layers.md#accent-colored-controls).

Kernel
: Here, a small program that computes pixels, not the core of the operating system. See [The white button](guide/the-white-button.md).

## Our evidence

Recording
: A log of the messages between real apps and Apple's WindowServer, made on our Big Sur virtual machine.

Sample
: One request in a recording. "Every sample" means [certain recordings](reference/reading.md#samples-and-words).

Run
: Apple's SkyLight on Darling, talking to our server.

Typed
: Said of a routine whose requests our code can read.
