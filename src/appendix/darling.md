# What Darling lacks

Gaps in Darling that stopped a Big Sur program. Each also shows something that macOS code relies on. All of it was seen in runs or read in Darling's source, as of the Darling commit that [Sugarplum](https://github.com/SugarplumProject/sugarplum) pins, December 2026. Sugarplum moved to a newer Darling on December 27, 2026, and only the entries on memory entries and the sandbox were checked again after that. Others may be closed by now.

## Kernel

| Missing or different | Met by |
| --- | --- |
| `MPO_TG_BLOCK_TRACKING` in `mach_port_construct` | WindowServer |
| Mach trap 95 (`mk_timer_arm_leeway`) | WindowServer. `mk_timer_arm` can stand in |
| Mach trap 11, syscalls 499 and 530 | WindowServer and its client |
| Syscall 551 (`freadlink`) | PackageKit, through Finder |
| Audit session ID is always 0 in tokens | `launchservicesd` |
| Protected segment decryption | Finder, Dock, SystemUIServer |

- **Memory entries are shared between processes, and with a file.** A `mach_make_memory_entry_64` entry sent to a second process in a message gives both the same pages, for a new entry (`MAP_MEM_NAMED_CREATE`), for one made over an allocated region (`MAP_MEM_VM_SHARE`, where the first process keeps its original addresses) and for one made over a file-backed `MAP_SHARED` mapping. For the file, what the second process wrote reached the file (checked from Linux), and it saw a later write to the file from Linux. [run] A read-only entry refused a writable mapping with `KERN_INVALID_RIGHT`, by the second process's report. [run] The Darling that we used until December 2026 made a copy of the file's pages instead, so neither write reached the other side. [run] Checked with [`memory_entry_probe.c`](https://github.com/SugarplumProject/sugarplum/blob/main/harness/probes/memory_entry_probe.c) on December 27, 2026.

## libxpc

| Stub | Effect |
| --- | --- |
| `xpc_dictionary_send_reply` does nothing | Async daemon replies are lost |
| `xpc_shmem_create` returns NULL for memory that the caller can only read; macOS shares it read-only. Fixed in [our fork](https://github.com/SugarplumProject/darling-libxpc/tree/sugarplum), not upstream | No LaunchServices [shared page](../desktop/launchservices.md#shared-information-page-command-110) |
| `xpc_copy_entitlement_for_token` | Entitlement checks see nothing |

## Services and libraries

- `libquarantine`: `NSBundle` cannot load plug-ins, and clearing state omits `ENOATTR`.
- Sandbox: Apple's `sandbox_check` gets half of the answer and takes it for a denial, whatever the question (before December 27, 2026 it could not ask at all, and returned -1). Apple's profiles do not apply. [run]
- `libdirhelper` and `confstr`: no user cache directory for some processes.
- No `sharedfilelistd` or `tccd`, and no `runningboardd` that serves Apple's clients.
- `accessx_np` (system call 284) was missing, and `setattrlist` refused every call that sets a creation date, until Darling added both in December 2026. Either one made [replacing a file](../desktop/save-and-open-panels.md#saving) through Foundation fail. [run]
- There is no HID event driver: `NXOpenEventStatus` gives 0, and the key repeat and double click times are 0. [run]
- `filecoordinationd` and `diskarbitrationd` do not understand Big Sur's clients: their messages have the format of a newer macOS. [run]
- OpenCL's [compiler daemon](../desktop/layers.md#accent-colored-controls) `CVMServer` and its `CVMCompiler` run since Darling has shared memory over XPC (December 2026), if two calls are answered for them. `sandbox_init` fails, and both then exit without a word, which leaves the app waiting. And the kernel has no `AppleMobileFileIntegrity`, so the compiled code can't be trusted. [run]
- `launchd` ignores a job plist that is group-writable.
- `libsystem_containermanager` and rootless calls are missing: `container_*`, `rootless_mkdir_datavault`, `rootless_convert_to_datavault`, `sandbox_container_path_for_audit_token`, `__user_local_dirname`. Trial, AppSandbox, AppContainer and ConfigurationProfiles import them.
- Darling's MonitorPanel, ClassroomKit, AccessibilitySupport, CoreML, EventKit, ConfigurationProfiles, KerberosHelper and `libScreenReader` lack classes, data or functions that Big Sur's ControlCenter stack binds. Use Apple's copies from the cache.
- Darling's stock SkyLight stubs return without writing out-parameters. A caller that reads a count from one, as MonitorPanel does from `SLSGetNumberOfDisplayModes`, gets stack garbage.

## Debug-level os_log

- Darling's `libsystem_trace` (`os_log.c`) answers `os_log_type_enabled()` true for every level and sends every `_os_log_impl` message, debug included, to syslogd over ASL (`_os_log_debug_impl` only forwards to it). Syslogd's rules store each one in `/var/log/libtrace_messages.asl` and `.log` and the ASL store. [binary] On macOS debug-level os_log is off by default: `os_log_type_enabled(log, OS_LOG_TYPE_DEBUG)` is false and callers skip formatting the message. [binary]
- During menu tracking `launchservicesd` alone logged about 600 messages a second, 82% of them debug (libxpc connection and LaunchServices cas), and darlingserver sat at about 25% CPU and syslogd's threads at about 33%, in the path of every synchronous LaunchServices request Finder makes. Measured on December 20, 2026. [run]
- A [library that we insert](https://github.com/SugarplumProject/compat/blob/main/src/crash_trace.c) drops debug messages unless the environment has `OS_ACTIVITY_MODE=debug`. With it, 30 rapid menu clicks were done 1.9 to 2.1 s after the last one, against 2.4 to 2.7 s before. [run]
- The other `libsystem_trace` exports that take a log or type are stubs in this build: `os_log_pack_send_and_compose` and `os_log_pack_compose` return NULL, `_os_signpost_pack_send` and signposts do nothing, `os_log_pack_send` and `_os_log_internal` abort as unimplemented. `os_log_is_enabled` answers true for any level. [binary]
