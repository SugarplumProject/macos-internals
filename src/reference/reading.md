# Marks and conventions

How to read the reference and the pages about the desktop. The words it uses are in [Terms](../terms.md).

## Marks

Every fact has a mark that says how we know it. They are the same in [The desktop](../desktop/overview.md) and in the reference.

| Mark | Meaning |
| --- | --- |
| 🍎 | Seen on the Big Sur reference VM. |
| 🔍 | Read from Apple's binary. |
| 🧪 | Seen in one of our runs, on Darling. |
| 💭 | Our conclusion, not checked. A meaning taken only from a routine's name is inferred. |
| 📖 | Said by Apple's public headers. |

A mark in a row covers the meaning in that row. Offsets, types, the values seen and the sample counts come from the recordings.

## Requirements

Lists headed "Requirements" say what a program has to do to work with Apple's side. Everything else explains.

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as described in [BCP 14](https://www.rfc-editor.org/info/bcp14) [[RFC2119](https://www.rfc-editor.org/rfc/rfc2119)] [[RFC8174](https://www.rfc-editor.org/rfc/rfc8174)] when, and only when, they appear in all capitals, as shown here.

Apple designed this protocol and publishes nothing about it. This book can't tell Apple's software what to do, so no requirement is about Big Sur. Each one is for one of these:

- A **server** that Big Sur's own SkyLight, unmodified, can use as its WindowServer.
- A **client** that sends these messages itself, without SkyLight.

Requirements are our conclusions about what such a program needs. Each one says what goes wrong otherwise, and has a mark. How we know a thing limits how strongly we may say it:

| What we know | Strongest key word |
| --- | --- |
| 🧪 It broke in a run without it. | MUST |
| 🔍 Apple's code refuses anything else, or relies on it. | MUST |
| 📖 Apple's public headers promise it. | MUST |
| 🍎 Big Sur did it in every sample. What happens otherwise is not known. | SHOULD |
| 💭 We concluded it, and a mistake would hurt. | SHOULD |

## Samples and words

**Samples** are requests in the four recordings of the `paired` scenario, a session with Calculator and TextEdit (`goal27-mig-paired`, `-2`, `-3` and `-nohost`, December 21, 2026): 24,450 requests of 155 routines. "Every sample" means these. A few routines are only in a fifth one, `goal27-mig-menu3` (December 23, 2026: Calculator's View menu opened and closed three times by mouse), a sixth one, `goal27-mig-dock` (December 25, 2026: Dock restarted twice, an app launched and another activated from it, and the app switcher opened with Command-Tab), or a seventh one, `goal27-mig-status-items` (December 25, 2026: SystemUIServer and ControlCenter restarted, and the menus of their items opened), and there "every sample" means that one; their sample count names it. An entry counts each recording on its own, as `paired`, `menu3`, `dock` and `status-items`, and a count that names none is for `paired`.

The recordings come from one VM with a 1280×800 display and no GPU, so a constant here may vary elsewhere.

A routine is **typed** when [`sugarplum_skylight_protocol`](https://sugarplumproject.github.io/rust/linux/sugarplum_skylight_protocol/index.html) decodes its request. "Our server" starts with one of these words:

| Word | Meaning |
| --- | --- |
| answered | Acts on the request, or answers from the server's own state or a fixed value we chose. |
| recorded | Answers, at least in part, with values copied from a recording. Each has an issue under [#109](https://github.com/SugarplumProject/sugarplum/issues/109). |
| stored | Keeps what was sent. The entry says if anything uses it. |
| provisional | Answers with a stand-in, such as a zeroed page or an empty list ([#108](https://github.com/SugarplumProject/sugarplum/issues/108)). |
| unhandled | Not typed, or typed and not acted on yet. The request gets -303, and the server logs the first one of each id. |

The server's log uses its own labels for some of these: a recorded answer is logged as `answered` or `provisional`. [Known unknowns](../appendix/unknowns.md) lists the recorded and the provisional ones.

## Reading an entry

- The blocks are the message from its first byte to its last, each with its offset. The rows below explain them.
- Under a field's name is its type and, for a named type, what is on the wire: `WindowId`, then `u32`. [Types](types.md) lists the named ones. `memory` is out-of-line memory.
- A field without a description is what its name and type say.
- "Seen" opens to the values in the recordings. "2 in 48, 5 in 32" is a value and the number of samples with it.
- An offset such as "36 + 4n" depends on a length before it.
- A hatched block is padding that is not initialized. Do not compare it. On a shared page it is a part that is not decoded, and says so.
- The entries of [Shared formats](formats.md) are read in the same way. The fields of an event have no fixed place, so each has its id where others have an offset.
- "What Big Sur does", "Not known" and the examples are closed until you open them.
- **Bytes** and **Rust**, in the corner of the window, switch the whole page. The Rust view shows the message as a struct, with the names and the types of its definition. It is one way to write it, and not part of the protocol. The link below it opens the type in the documentation of [Sugarplum's code](https://github.com/SugarplumProject/rust). That can look different: there a point, a size, a rectangle and a transform are those of the crate `euclid`, and a few requests have another shape.
- An offset that is written as "after" something is after a string or an array, whose length varies.
- The rows leave out the header, the number of descriptors, the NDR record and the status. A simple reply has a status (`i32`) at 32, and its values start at 36. "Status only" means that there are no values. A reply with descriptors has no status: an error comes as the 36-byte error reply instead. [binary]
- `u8` is one byte, followed by three bytes that are not initialized. `str` is an inline string with its NUL, padded to 4 bytes. 64-bit fields are aligned to 4 bytes, not 8.
