# Mach messages

## What a Mach call costs on Darling

2026-12-31 · 20G1443 · [run] and [mac] · SugarplumProject/sugarplum#60

Measured with the same small program in two virtual machines on one computer, thousands of rounds, medians:

| | Big Sur | Darling |
| --- | --- | --- |
| BSD system call (`getppid`) | 0.3 µs | 0.5 µs |
| Cheapest Mach trap (`task_self_trap`) | 0.3 µs | 11 µs |
| A message to a port of one's own, sent and received in one call | 0.6 µs | 15 µs |
| Request and reply between two processes | 9 µs | 51 µs |
| The same, if the server receives and replies in two calls | 10 µs | 64 µs |
| One byte over a Unix socket and back | 10 µs | 12 µs |

Darling asks `darlingserver` over a socket for every Mach trap, so the cheapest one costs as much as waking another process [inferred]. The size of a message hardly matters: 1 KiB in each direction adds 1 to 2 µs.

What follows from it: a server on Darling saves about 13 µs for each request if it replies and receives in one `mach_msg` call, as `mach_msg_server` does. To make the trap itself faster, Darling would have to answer some of them without its server. That would help every app, but it is a large change and nobody has tried it.

Those are rounds without a break. An app does not ask like that, and with 1 ms of sleep before each round everything on Darling takes four to seven times as long: 77 µs for the cheapest trap, 201 µs for request and reply, 56 µs for the socket. The processors of the virtual machine go to sleep in the break, and each hand-over between two processes waits for one to wake up [inferred]. Not measured on Big Sur yet.
