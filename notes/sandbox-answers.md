# Sandbox answers

## How the kernel answers `sandbox_check`

2026-12-27 · 20G1443 · [binary] [run] · SugarplumProject/sugarplum#131, SugarplumProject/sugarplum#143

`sandbox_check` in `libsystem_sandbox` is one call of the `Sandbox` policy: `__sandbox_ms("Sandbox", 2, block)`. The block has 64-bit slots: a pointer to the answer, the process ID, the operation (NULL asks whether the process is sandboxed), the filter type, its argument and flags. The answer is 64 bits too. The library fills it with `0xaa` bytes before the call and returns 1 for everything but 0. If the call itself fails, it returns -1. [binary]

So -1 means "could not ask", and callers treat it differently. A caller that tests for a denial (`> 0`) goes on, one that wants a clear yes (`== 0`) takes it for a no.

- The Darling that Sugarplum used until December 27, 2026 did not know the call, so every answer was -1. That is what the book calls a refusal in "Preferences and the sandbox": Darling never decided anything. [run]
- The newer one serves the call but writes only 32 bits of the answer. Big Sur's library then returns 1 for every question, also for whether the process is sandboxed. Darling's own library is fine, because its answer is 32 bits wide. [run]

## Why TextEdit said "You don't own the file"

2026-12-27 · 20G1443 · [binary] [run] · SugarplumProject/sugarplum#131

Before AppKit saves over a document it calls `-[NSDocument _autosavingPossibilityConcern]`. That asks `sandbox_check` whether the process is sandboxed (`> 0`). If so, it asks for `file-write-data` on the file, and a denial gives concern 4, with the text "You don't own the file … and don't have permission to write to it". The window title says "Locked". Neither the owner nor the permissions of the file are looked at on this path. [binary] With the wrong answer above, TextEdit could save a new document, but not one that it had opened. [run]

## `darling shutdown` sends SIGTERM

2026-12-27 · [run] · SugarplumProject/sugarplum#131

A newer Darling ends launchd's jobs with SIGTERM when the prefix shuts down. A crash tracer that catches every signal records these too, so signal 15 alone is no sign of a crash.
