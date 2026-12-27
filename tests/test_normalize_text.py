import eolify
import pytest


@pytest.mark.parametrize(
    "text, lf",
    [
        ("", ""),
        ("no final newline", "no final newline"),
        ("one\r\ntwo\rthree\n", "one\ntwo\nthree\n"),
        ("trailing\r", "trailing\n"),
        ("\r\r\n\n", "\n\n\n"),
        ("café\r\n日本語\r🙂", "café\n日本語\n🙂"),
    ],
)
@pytest.mark.parametrize("mode", [eolify.Mode.LF, eolify.Mode.CRLF, "\n", "\r\n"])
def test_normalize_text(text, lf, mode):
    expected = lf if mode in (eolify.Mode.LF, "\n") else lf.replace("\n", "\r\n")
    assert eolify.normalize_text(text, mode) == expected


def test_normalize_text_rejects_invalid_mode():
    with pytest.raises(ValueError):
        eolify.normalize_text("text", "\r")
