# Save panel and the file extension

## TextEdit hides the extension of a file it saves

2026-12-28 · 20G1443 · [run] · SugarplumProject/sugarplum#131, SugarplumProject/sugarplum#190

When a new document is saved through the save panel and the name is typed without an extension, the file gets `.rtf`, and its Finder info gets the flag that hides the extension (0x10 in the two bytes at offset 8). AppKit then shows the name without `.rtf`, for example in the notice that a volume does not support permanent version storage. The Darling used until December 27, 2026 lost the flag, because its `setattrlist` did not set the Finder info, so the name was shown with `.rtf`.
