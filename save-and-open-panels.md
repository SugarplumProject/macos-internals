# Save and open panels

Build: Big Sur `20G1443`, Intel `x86_64`. The runs are TextEdit on Darling with Apple's SkyLight, December 27, 2026.

## Where a panel runs

- `+[NSSavePanel savePanel]` and `+[NSOpenPanel openPanel]` make one of two kinds of panel. The default setting `NSUseRemoteSavePanel` chooses: normally the panel runs in an XPC service, and the app shows it through ViewBridge's `NSRemoteView`. **[binary]**
- With `-NSUseRemoteSavePanel NO` the panel is an `NSLocalSavePanel` or `NSLocalOpenPanel`, built inside the app from FinderKit and DesktopServicesPriv. **[binary]** **[run]** Darling stubs ViewBridge, so we use this one ([#158](https://github.com/SugarplumProject/sugarplum/issues/158)).

## What the panel in the app needs

- **An event tap.** FinderKit places a listen-only tap for modifier key changes (`PlaceTap`, mask `0x1000`) and crashes if WindowServer does not know the request. **[run]**
- **The volume of the folder it shows.** DesktopServicesPriv looks the folder's volume up in the list from `getfsstat`, and crashes if it is missing. Darling lists only the prefix's own mounts, not `/Volumes/SystemRoot`. **[run]** A volume added to the list also gets a disk on Finder's desktop, unless it has the flag `MNT_DONTBROWSE`. **[run]**
- **CloudDocs.** FinderKit opens the framework by its short path (`CloudDocs.framework/CloudDocs`). Without it DesktopServicesPriv crashes, because `-[NSURL br_isInSyncedLocation]` does not exist. **[run]**

## The iCloud alert

FinderKit asks Apple's `bird` daemon for the state of the iCloud account, through `BRPrimaryiCloudAccountCopyStatus`. **[binary]** For any error it shows "iCloud Drive may not work properly", once in each process. **[binary]** **[run]** No setting that we found turns it off. `bird` does not run under Darling, so the alert appears over the first panel. Finder's alert at login ([#29](https://github.com/SugarplumProject/sugarplum/issues/29)) probably has the same cause. **[inferred]**

## File types of the open panel

`-[NSDocumentController beginOpenPanel:forTypes:completionHandler:]` turns the app's document types into file extensions and gives them to `setAllowedFileTypes:`, which raises "File types array cannot be empty" for an empty list. **[binary]** Nothing shows or logs the exception, so Cmd+O seems to do nothing. **[run]** This happens if the LaunchServices database lacks the [standard types](launch-services.md#database-lsd). The only sign in the log is one line for each type: "An NSDocumentController returned nil when sent -fileExtensionsFromType:". **[run]**
