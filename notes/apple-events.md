# Apple events

## How an app finds another one's event port (`appleeventsd`)

2027-01-01 · 20G1443 · marked at each line · SugarplumProject/sugarplum#292, runs `dock-launch-6` to `-9`

- An app registers with the daemon as it starts: `_AERegisterCurrentApplicationInfomationWithAppleEventsD` sends message 100 (`kAECheckinApp`) over XPC to `com.apple.coreservices.appleevents`, with its ASN, names, bundle id, signature and a send right for its event port. [run]
- If there is no such service at that time, the connection is invalid and the app does not reconnect by itself (`sAutomaticallyReconnectToAppleEventsD = false`). The daemon posts `com.apple.coreservices.appleevents.startup` when it starts, and clients connect on that. [binary, from the log texts]
- `AESendMessage` to an app named by PSN asks the daemon for the port with message 300 (`kAELookupClientPort`). An empty list in the reply becomes `procNotFound`. [run]
- The daemon refuses a lookup by a sandboxed app without entitlement: it logs "attempted to lookup … but was denied due to sandboxing" and answers success with an empty list. [run]
- It asks `sandbox_check_by_audit_token` with no operation. A result over 0 is sandboxed, and -1 makes it "assume it is in an entitlement-less sandboxed application". So "could not ask" counts as sandboxed here, unlike in the apps. [run, binary]
- The receiver asks the daemon about the sender too, and answers `errAEPrivilegeError` (-10004) for a sandboxed one, also for `aevt/rapp`, which is on its "safe list". [run]
- It also asks `tccd` for the designated requirement of each app. Without `tccd` it goes on. [run]
- On a Mac the job runs as `_appleevents` (55), on demand, with `--server`. `--nosandbox` keeps it from entering its own sandbox. [mac, binary]
