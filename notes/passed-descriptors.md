# Passing descriptors over a Unix socket

## macOS keeps descriptors that nobody asked for, and has its own error for a full socket

2026-12-29 · 26B131 (macOS 27.2.1, not tried on 20G1443) · [mac] · SugarplumProject/sugarplum#229, tests of `sugarplum-ipc`

Two differences from Linux, for descriptors that are sent with `SCM_RIGHTS`:

- The receiver takes the bytes with a plain `read`. macOS still opens the descriptors in the process, and nothing tells it. Linux closes them.
- The sender's socket is full. macOS answers `sendmsg` with `EMSGSIZE` if there are descriptors with the bytes, and not with `EAGAIN`. So code that waits only at `EAGAIN` takes a full socket for a broken one.

## Darling can use memory that a Linux program made and sent

2026-12-29 · 20G1443 · [run] · SugarplumProject/sugarplum#229, mode `window-buffer`

A Linux program makes a memfd, seals its size and sends it over a Unix socket. A Mach-O program in Darling gets it with `recvmsg`, maps it and closes the descriptor. Both then see what the other writes. `ftruncate` fails because of the seals. From Darling's source, the other direction should work too, but we did not try it. [inferred]
