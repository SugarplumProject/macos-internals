# Regions and property lists

## Region

{{format Region}}

The code is [`region`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_base/formats/region/index.html).

## Property list

{{format PropertyList}}

The [`plist`](https://docs.rs/plist) crate reads and writes them. [Our `plist` module](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol_base/formats/plist/index.html) accepts only the binary format and, before decoding, refuses a list whose objects would take more than 4 MiB decoded: a list may name one object many times, so a small one can stand for a huge value.
