# The shared cache and libobjc

## libobjc needs the selector table of its own cache

2026-12-27 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#131

The cache has a table of every selector in its libraries. libobjc's `__objc_opt_ro` section starts with a header that says how far away the table is: 1.6 GB in Big Sur, far outside the section, so a check against the section's end would reject it [run]. The table's header has a version: 15 in Big Sur, 16 in later systems, with another layout [binary]. libobjc asks libdyld for a selector with `_dyld_get_objc_selector`, before it makes one of its own.

Darling's libdyld learned to read version 16 and stopped reading 15. The first Objective-C call in every process then failed with `+[OS_os_log class]: unrecognized selector`, although `NSObject` has that method [run]. The method lists in the cache point at the strings of the table, and selectors are compared by address. So a selector that libobjc registers itself is a different one with the same name [inferred]. With a lookup in the version 15 table the same programs run [run].

## A weak library that is there but does not fit is worse than none

2026-12-27 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#131

Big Sur's CoreAudio links AppServerSupport weakly, WebCore links NetworkExtension weakly and CoreImage links GraphVisualizer weakly [binary]. Calculator and TextEdit run without all three [run]. Once Darling had its own AppServerSupport, both ended at launch, because it expects `NSError` in CoreFoundation, and in Big Sur the class is in Foundation [run]. Apple's AppServerSupport needs `_launch_job_routine`, `_launch_job_routine_async` and `_xpc_service_routine` from libSystem, and NetworkExtension needs the `NEHelper` functions [binary].

An empty library at the same path works like a missing one for a weak import, which is then null [run]. It does not for a library that is opened by name: LaunchServices opens MobileInstallation, takes the success for proof that the functions are there, and calls a null pointer. `lsd` then crashed at every start, 14 times in one run [run]. A file that is no library at all makes both cases fail cleanly [run].

## Libraries from the cache need all their functions at launch

2026-12-27 · 20G1443 · [run] · SugarplumProject/sugarplum#131

The dyld that takes single libraries from the cache binds all their strong imports when the program starts. One missing function ends the program, even if nothing would ever call it. LoggingSupport needs `_os_trace_getxattr_at`, which Darling's libsystem_trace lacks. A stand-in that always fails was enough for Finder [run].

## The pointers can be adjusted in the file, and dyld then touches no page

2027-01-02 · 20G1443 · [run] [binary] · SugarplumProject/sugarplum#304

The Intel cache of Big Sur has one part with pointers to adjust: 226 MB, with 15,369,295 packed pointers on 50,530 of its 57,960 pages (slide info version 2) [binary]. A dyld that maps the cache privately unpacks all of them when a program starts, so each program has 197 MB of its own before it does anything [run]. With slide 0 the result is the same every time: in a running program all but 417 pages were the same as in a file that was adjusted beforehand [run]. Those 417 are probably what the program wrote itself [inferred].

The table has a value for a page with nothing to adjust, `DYLD_CACHE_SLIDE_PAGE_ATTR_NO_REBASE` (0x4000). With the pointers unpacked in the file and that value for every page, the unchanged dyld writes to none of them. A small program that loads AppKit's libraries then had 16 MB of its own instead of 211 MB, and ran in 0.84 s instead of 1.11 s [run].

This works only because nothing checks the signature of the file, and only with slide 0. dyld takes a random slide up to `maxSlide` in the header (`0x360000`), unless the system counts as Apple-internal, which Darling says by default [public]. With `maxSlide` set to 0 it cannot [public]. A Mac needs no such thing: public sources say that its kernel adjusts a page when it is first used, and shares it [inferred].
