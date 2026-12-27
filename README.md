# Eolify — LF and CRLF conversion for text, files, and streams

Normalize mixed LF, CRLF, and lone CR line endings to consistent LF or CRLF in
Python. Convert strings, copy files, or process binary streams through file-like
objects and callbacks.

File and stream conversion use bounded normalization buffers and correctly handle
CRLF sequences split across chunks. The normalization engine is implemented in
Rust using the [eolify crate](https://crates.io/crates/eolify).

[![PyPI](https://img.shields.io/pypi/v/eolify.svg)](https://pypi.org/project/eolify/)

## When to use Eolify

- **Convert CRLF to LF or LF to CRLF** in existing text or generated output.
- **Normalize large files** without loading the complete input into memory.
- **Process binary streams** without decoding and re-encoding text, including
  file-like objects and read/write callbacks in an existing pipeline.
- **Handle mixed line endings** consistently, including lone CR characters and
  CRLF pairs that arrive in separate reads.

### When Python's built-in newline handling is enough

For ordinary text-file reading, `open(..., newline=None)` already recognizes LF,
CRLF, and CR and translates them to `\n`. Text-mode output can also translate
newlines. If you already decode text with a known encoding and those behaviors
meet your needs, the standard library may be sufficient.

Eolify is useful when you want explicit conversion of strings or byte streams,
without adding text decoding to a binary I/O pipeline. It does not detect or
convert character encodings.

## Installation

```sh
pip install eolify
```

Requires **Python 3.9 or newer**. The PyPI package and import name are `eolify`;
the source repository is named `eolify-py`.

Pre-built CPython wheels are published for Linux x86-64, Windows x86-64, and
macOS ARM64. Linux wheels currently require glibc 2.34 or newer. On platforms
without a compatible wheel, installation builds from source and requires a Rust
toolchain supporting edition 2024 and the package's dependencies.

## Quick start

### Normalize a string

```python
import eolify

text = "one\r\ntwo\rthree\n"

assert eolify.normalize_text(text, eolify.Mode.LF) == "one\ntwo\nthree\n"
assert eolify.normalize_text(text, eolify.Mode.CRLF) == "one\r\ntwo\r\nthree\r\n"
```

`normalize_text()` returns a new string containing the complete output. Use file
or stream conversion when you do not want to hold the full result in memory.

### Convert a file

```python
import eolify

eolify.normalize_file("input.txt", "output.txt", eolify.Mode.LF)
```

Use `Mode.CRLF` for CRLF output. Paths may be strings or path-like objects such as
`pathlib.Path`. By default, the destination must not already exist. Pass
`overwrite=True` to allow an existing destination to be replaced.

Always use a different file for the destination. This API does not perform an
in-place conversion; overwriting the source can truncate it, including when two
paths refer to the same file. On failure, a partially written destination may
remain.

### Normalize a binary stream

```python
import eolify

with open("input.txt", "rb") as source:
    with open("output.txt", "wb") as destination:
        eolify.normalize_stream(source, destination, eolify.Mode.LF)
```

The source must return bytes, and the destination must accept bytes. Text-mode
streams such as `StringIO` are not supported. Eolify flushes the destination if it
provides `flush()` and leaves caller-owned streams open.

## Line ending behavior and encodings

| Input | LF output | CRLF output |
| --- | --- | --- |
| LF (`\n`) | `\n` | `\r\n` |
| CRLF (`\r\n`) | `\n` | `\r\n` |
| Lone CR (`\r`) | `\n` | `\r\n` |

Input may contain any mixture of these styles. A CRLF pair is one line ending,
including across chunk boundaries. A trailing CR is normalized at end of input;
text without a final line ending does not gain one. CR is an input format only.

File and stream conversion operate on the bytes `0x0D` and `0x0A`, preserving
other bytes. Use them with UTF-8 or other encodings in which those bytes represent
CR and LF. They are not suitable for direct conversion of UTF-16, UTF-32, or
arbitrary binary files. Decode such text first and use `normalize_text()`.

## API reference

| Function | Input | Result |
| --- | --- | --- |
| `normalize_text(text, mode)` | A Python `str` | A normalized `str` |
| `normalize_file(source, destination, mode, overwrite=False)` | Two file paths | Copies and normalizes; returns `None` |
| `normalize_stream(source, destination, mode)` | Binary file-like objects or callbacks | Copies and normalizes; returns `None` |

All functions accept `Mode.LF` or `Mode.CRLF`. The equivalent strings `"\n"` and
`"\r\n"` are also accepted. Other mode strings raise `ValueError`.

### Stream callbacks

For callback integration, use the same `normalize_stream()` function:

```python
import eolify
from io import BytesIO

source = BytesIO(b"one\r\ntwo\rthree\n")
output = bytearray()

def write(data: bytes) -> int:
    output.extend(data)
    return len(data)

eolify.normalize_stream(source.read, write, eolify.Mode.LF)
assert output == b"one\ntwo\nthree\n"
```

A read callback receives a positive maximum byte count and must return at most
that many bytes. Return `b""` only at end of input. A write callback must return
the number of bytes accepted; partial writes are supported. Callback destinations
have no automatic flush callback, so flush any underlying buffered output yourself.

The API is synchronous; callbacks must not be async functions.

## Development

```sh
python -m pip install ".[test]"
python -m pytest
```

CI builds and installs wheels on Linux, Windows, and macOS and runs the Python
tests with CPython 3.9 and 3.15. Publishing also requires tests against the built
wheels to pass.

## License

[MIT](https://github.com/cygnus9/eolify-py/blob/main/LICENSE).
