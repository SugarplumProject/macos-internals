# Icons

How the Dock and Finder get the icons of apps and documents.

- Dock gets icons from `com.apple.iconservices` (the user agent) and `com.apple.iconservices.store`. [run]
- The root variant of the agent rejects peers with a UID above 500, so desktop apps need the per-user agent. [binary] [run]
- Both processes must agree on the user cache directory (`confstr` `0x10002`). [run]
- Dock looks an app's icon up in the store itself (`com.apple.iconservices/store.index` in that directory), once per run. On a miss it asks the agent, which generates the icon and adds it to the store, so a new prefix gets its first hits on the second run. [run]
- A document icon is made from the page and a scaled picture on it. The agent scales with CoreImage, which needs its compiler, `/usr/lib/libFosl_dynamic.dylib`. Without that library the agent crashes, launchd starts it again, and the app waits for a synchronous reply that never comes. Finder hung this way when it switched to list view. [run]
- The services announce themselves, and log each step of the store, only at debug level. [run]
- `CoreTypes`, `IconFoundation` and `IconServices` resources must be present, or AppKit asserts on a nil image. [run]
