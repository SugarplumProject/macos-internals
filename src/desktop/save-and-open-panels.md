# Save and open panels

Where the panels run, what they need from the system, and how a document is saved. The runs are TextEdit on Darling with Apple's SkyLight, December 27, 2026. The guide tells one failure as a story: [Only the last letter counts](../guide/only-the-last-letter-counts.md).

## Where a panel runs

- `+[NSSavePanel savePanel]` and `+[NSOpenPanel openPanel]` make one of two kinds of panel. The default setting `NSUseRemoteSavePanel` chooses: normally the panel runs in an XPC service, and the app shows it through ViewBridge's `NSRemoteView`. [binary]
- With `-NSUseRemoteSavePanel NO` the panel is an `NSLocalSavePanel` or `NSLocalOpenPanel`, built inside the app from FinderKit and DesktopServicesPriv. [binary] [run] Darling stubs ViewBridge, so we use this one ([#158](https://github.com/SugarplumProject/sugarplum/issues/158)).

## What the panel in the app needs

- **An event tap.** FinderKit places a listen-only tap for modifier key changes (`PlaceTap`, mask `0x1000`) and crashes if WindowServer does not know the request. [run]
- **The volume of the folder it shows.** DesktopServicesPriv looks the folder's volume up in the list from `getfsstat`, and crashes if it is missing. Darling lists only the prefix's own mounts, not `/Volumes/SystemRoot`. [run] A volume added to the list also gets a disk on Finder's desktop, unless it has the flag `MNT_DONTBROWSE`. [run]
- **CloudDocs.** FinderKit opens the framework by its short path (`CloudDocs.framework/CloudDocs`). Without it DesktopServicesPriv crashes, because `-[NSURL br_isInSyncedLocation]` does not exist. [run]

## The iCloud alert

FinderKit asks Apple's `bird` daemon for the state of the iCloud account, through `BRPrimaryiCloudAccountCopyStatus`. [binary] For any error it shows "iCloud Drive may not work properly", once in each process. [binary] [run] No setting that we found turns it off. `bird` does not run under Darling, so the alert appears over the first panel. Finder's alert at login ([#29](https://github.com/SugarplumProject/sugarplum/issues/29)) probably has the same cause. [inferred]

## File types of the open panel

`-[NSDocumentController beginOpenPanel:forTypes:completionHandler:]` turns the app's document types into file extensions and gives them to `setAllowedFileTypes:`, which raises "File types array cannot be empty" for an empty list. [binary] Nothing shows or logs the exception, so Cmd+O seems to do nothing. [run] This happens if the LaunchServices database lacks the [standard types](launchservices.md#database-lsd). The only sign in the log is one line for each type: "An NSDocumentController returned nil when sent -fileExtensionsFromType:". [run]

## Which files the open panel greys out

- AppKit decides for each file from its type identifier (UTI). TextEdit's list holds only type identifiers, so a file whose type is not known yet counts as not allowed. [binary] [run]
- To draw a row FinderKit asks only for a type that is already cached. The first question starts the lookup and gets nothing, so the row is drawn grey. The row keeps that state until it is configured again, for example by a change message for the file; drawing it again is not enough. [binary] [run]
- So a file that was saved a moment ago, in a folder that the app has already listed, can be grey in the next open panel and still be selectable. After the selection its name stays pale and Open is enabled. It depends on the moment: of two tries on real macOS, one file was grey for the 5 seconds we watched. [mac] Under Darling it was grey every time. [run]

## Selecting a file by typing its name

Letters typed within twice the key repeat delay of each other belong to one search. FinderKit gets the delay from HIToolbox's `LMGetKeyThresh`, which asks the HID driver once in each process (`NXKeyRepeatThreshold`). [binary] The driver's defaults are 0.5 s until a key repeats, 0.083 s between repeats and 0.5 s for a double click. [mac] Without a HID driver all three are 0, and then every letter starts a new search: only a file whose name begins with the last letter is found. [run]

## Saving

- **File coordination.** Foundation asks the daemon `filecoordinationd` before it writes a document, and also before TextEdit's Make Plain Text. Big Sur's daemon runs on Darling. Darling's own answers in the message format of a newer macOS, which Big Sur's Foundation reports as a crash of the daemon. [run] Foundation's part of the daemon releases its disk arbitration session without checking that it got one. [binary]
- **Replacing a file.** A document is written to a new folder next to the old file, named after the file with `.sb-` and random characters. `NSFileManager`'s replace function (in CoreServicesInternal) then: [binary] [run]
  1. asks `accessx_np` whether the old file may be written, and stops at any error of the call itself;
  2. copies the old file's creation date, permissions and extended attributes to the new file, and stops if `setattrlist` refuses;
  3. swaps the two files with `renamex_np` and `RENAME_SWAP`, and deletes the old one.
- **Older versions.** After the swap `NSDocument` keeps the old file as a version, through the private framework GenerationalStorage. Foundation looks for the framework's folder on disk and then opens it by its short path, although the code is in the shared cache. If it does not find the folder, it reads an error that nobody has set, and the app crashes after the file was saved. [binary] [run]
- **Volumes without versions.** The daemon `revisiond` keeps the versions on volumes that support it. On another volume the framework keeps them in `~/Library/Autosave Information` while the document is open, without the daemon. When the document closes, AppKit says that the volume "does not support permanent version storage" and that older versions will be gone. [run]
