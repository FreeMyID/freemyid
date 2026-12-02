"""A helper's setup file cannot carry a password, token, key, or unknown key.

Fake people only. No network.
"""
from __future__ import annotations

import socket
from pathlib import Path

import pytest
import yaml

from freemyid.setup_config import SetupFileError, load

_PASSWORD_SENTENCE = (
    "never put the password in the file; use password_env or password_file"
)
_TOKEN_SENTENCE = "do not put a token in this file"
_KEY_SENTENCE = "do not put a key in this file"
_BLOCK_SENTENCE = "do not put a key block in this file"


@pytest.fixture(autouse=True)
def _block_network(monkeypatch: pytest.MonkeyPatch, freemyid_env: Path) -> None:
    """Any socket use fails, including localhost. The shared fixture still allows it."""
    assert isinstance(freemyid_env, Path)

    def _blocked(*_args: object, **_kwargs: object) -> None:
        raise OSError("network blocked")

    monkeypatch.setattr(socket.socket, "connect", _blocked)
    monkeypatch.setattr(socket, "create_connection", _blocked)


def _base() -> dict:
    return {
        "version": 1,
        "consent": {
            "agreed": True,
            "signed_name": "Jane Q Testperson",
            "basis": "self",
        },
        "person": {
            "name": {"first": "Jane", "middle": "Q", "last": "Testperson"},
            "addresses": [{
                "street": "100 Example Road",
                "city": "Springfield",
                "state": "IL",
                "current": True,
            }],
        },
    }


def _mailbox() -> dict[str, str]:
    return {
        "provider": "gmail",
        "address": "jane.removals@example.com",
        "password_env": "FREEMYID_TEST_MAIL_PASSWORD",
    }


def _write(path: Path, data: object) -> Path:
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def _problems(tmp_path: Path, data: dict) -> list[str]:
    with pytest.raises(SetupFileError) as caught:
        load(_write(tmp_path / "setup.yaml", data))
    return list(caught.value.problems)


def _put(data: dict, place: str, key: str, value: str) -> str:
    if place == "root":
        data[key] = value
        return key
    if place == "mail":
        data["mail"] = {key: value}
        return f"mail.{key}"
    if place == "mailbox":
        box = _mailbox()
        box[key] = value
        data["mailbox"] = box
        return f"mailbox.{key}"
    if place == "address":
        data["person"]["addresses"][0][key] = value
        return f"person.addresses.0.{key}"
    if place == "notes":
        data["notes"] = [{key: value}]
        return f"notes.0.{key}"
    raise AssertionError(place)


def test_socket_use_is_blocked() -> None:
    with pytest.raises(OSError, match="network blocked"):
        socket.create_connection(("127.0.0.1", 9))
    with pytest.raises(OSError, match="network blocked"):
        socket.create_connection(("localhost", 9))
    with pytest.raises(OSError, match="network blocked"):
        socket.socket().connect(("localhost", 9))
    with pytest.raises(OSError, match="network blocked"):
        socket.socket().connect(("example.test", 80))


def test_valid_file_passes(tmp_path: Path) -> None:
    cfg = load(_write(tmp_path / "setup.yaml", _base()))
    assert cfg.person.name.first == "Jane"
    assert cfg.person.name.last == "Testperson"
    assert cfg.consent.signed_name == "Jane Q Testperson"
    assert cfg.person.addresses[0].city == "Springfield"
    assert cfg.person.addresses[0].state == "IL"


def test_password_env_and_password_file_still_pass(tmp_path: Path) -> None:
    by_env = _base()
    by_env["mailbox"] = _mailbox()
    by_env["person"]["addresses"][0]["street"] = "Old Password Road"
    cfg = load(_write(tmp_path / "env.yaml", by_env))
    assert cfg.mailbox is not None
    assert cfg.mailbox.password_env == "FREEMYID_TEST_MAIL_PASSWORD"
    assert cfg.mailbox.password_file is None
    assert cfg.person.addresses[0].street == "Old Password Road"

    by_file = _base()
    by_file["mailbox"] = {
        "provider": "gmail",
        "address": "jane.removals@example.com",
        "password_file": "fake-password.txt",
    }
    cfg = load(_write(tmp_path / "file.yaml", by_file))
    assert cfg.mailbox is not None
    assert cfg.mailbox.password_file == "fake-password.txt"
    assert cfg.mailbox.password_env is None


def test_shipped_example_still_loads() -> None:
    example = (
        Path(__file__).resolve().parents[2]
        / "docs" / "examples" / "setup-config.example.yaml"
    )
    cfg = load(example)
    assert cfg.person.name.last == "Testperson"
    assert cfg.person.addresses[0].city == "Springfield"
    assert cfg.mailbox is not None
    assert cfg.mailbox.password_env == "FREEMYID_MAILBOX_PASSWORD"


def test_mailbox_password_keeps_the_existing_sentence(tmp_path: Path) -> None:
    data = _base()
    data["mailbox"] = {
        "provider": "gmail",
        "address": "jane.removals@example.com",
        "password": "fake-inline-password-marker",
    }
    problems = _problems(tmp_path, data)
    assert problems == [f"mailbox: {_PASSWORD_SENTENCE}"]
    assert "fake-inline-password-marker" not in problems[0]


def test_unknown_key_still_uses_the_did_you_mean_hint(tmp_path: Path) -> None:
    data = _base()
    data["mailbox"] = _mailbox()
    data["mailbox"]["passwrod"] = "fake-inline-password-marker"
    data["person"]["name"]["frist"] = "not-shown"
    problems = _problems(tmp_path, data)
    assert sorted(problems) == sorted([
        "person.name.frist: is not a setting Free My ID knows; did you mean first?",
        ("mailbox.passwrod: is not a setting Free My ID knows; "
         "did you mean password_env or password_file?"),
    ])
    text = "\n".join(problems)
    assert "fake-inline-password-marker" not in text
    assert "not-shown" not in text
    assert _TOKEN_SENTENCE not in text
    assert _BLOCK_SENTENCE not in text


@pytest.mark.parametrize(
    ("key", "marker"),
    [
        ("password_hint", "fake-hint-marker"),
        ("user_password", "fake-user-password-marker"),
        ("passwords", "fake-passwords-marker"),
        ("api_token", "fake-token-marker"),
        ("token_file", "fake-token-file-marker"),
    ],
)
def test_password_or_token_substring_is_not_a_secret_key(
    key: str, marker: str, tmp_path: Path,
) -> None:
    data = _base()
    data["mailbox"] = _mailbox()
    data["mailbox"][key] = marker
    problems = _problems(tmp_path, data)
    text = "\n".join(problems)
    assert f"mailbox.{key}: is not a setting Free My ID knows" in text
    assert marker not in text
    assert _TOKEN_SENTENCE not in text
    assert _KEY_SENTENCE not in text
    assert _BLOCK_SENTENCE not in text
    assert _PASSWORD_SENTENCE not in text


@pytest.mark.parametrize(
    ("place", "key", "marker", "sentence"),
    [
        ("root", "password", "fake-inline-password-marker", _PASSWORD_SENTENCE),
        ("root", "Password", "fake-inline-password-marker", _PASSWORD_SENTENCE),
        ("root", "app_password", "fake-app-password-marker", _PASSWORD_SENTENCE),
        ("root", "APP_PASSWORD", "fake-app-password-marker", _PASSWORD_SENTENCE),
        ("root", "token", "fake-token-marker", _TOKEN_SENTENCE),
        ("root", "Token", "fake-token-marker", _TOKEN_SENTENCE),
        ("root", "api_key", "fake-api-key-marker", _KEY_SENTENCE),
        ("root", "API_KEY", "fake-api-key-marker", _KEY_SENTENCE),
        ("mail", "password", "fake-inline-password-marker", _PASSWORD_SENTENCE),
        ("mail", "Token", "fake-token-marker", _TOKEN_SENTENCE),
        ("mailbox", "token", "fake-token-marker", _TOKEN_SENTENCE),
        ("mailbox", "api_key", "fake-api-key-marker", _KEY_SENTENCE),
        ("mailbox", "app_password", "fake-app-password-marker", _PASSWORD_SENTENCE),
        ("mailbox", "Password", "fake-inline-password-marker", _PASSWORD_SENTENCE),
        ("address", "token", "fake-token-marker", _TOKEN_SENTENCE),
        ("notes", "api_key", "fake-api-key-marker", _KEY_SENTENCE),
    ],
)
def test_forbidden_key_names_the_key_and_hides_the_value(
    place: str, key: str, marker: str, sentence: str, tmp_path: Path,
) -> None:
    data = _base()
    path = _put(data, place, key, marker)
    problems = _problems(tmp_path, data)
    text = "\n".join(problems)
    line = f"{path}: {sentence}"
    assert line in problems
    assert marker not in text
    assert "-----BEGIN" not in text
    if place in {"root", "mailbox", "address"}:
        assert problems == [line]


def _block(marker: str) -> str:
    return f"-----BEGIN PRIVATE KEY-----\n{marker}\n-----END PRIVATE KEY-----\n"


def test_begin_block_names_the_key_and_hides_the_value(tmp_path: Path) -> None:
    marker = "FAKE-BEGIN-KEY-MARKER"
    data = _base()
    data["person"]["addresses"][0]["street"] = _block(marker)
    data["person"]["emails"] = [_block(marker)]
    data["notes"] = {"body": _block(marker)}
    problems = _problems(tmp_path, data)
    text = "\n".join(problems)
    assert "person.addresses.0.street: " + _BLOCK_SENTENCE in problems
    assert "person.emails.0: " + _BLOCK_SENTENCE in problems
    assert "notes.body: " + _BLOCK_SENTENCE in problems
    assert marker not in text
    assert "-----BEGIN" not in text
    assert "PRIVATE KEY" not in text


def test_begin_block_in_an_approved_key_is_still_rejected(tmp_path: Path) -> None:
    marker = "FAKE-BEGIN-KEY-MARKER"
    data = _base()
    data["mailbox"] = _mailbox()
    data["mailbox"]["password_env"] = _block(marker)
    problems = _problems(tmp_path, data)
    assert problems == [f"mailbox.password_env: {_BLOCK_SENTENCE}"]
    assert marker not in problems[0]
    assert "-----BEGIN" not in problems[0]


def test_several_secrets_are_named_without_their_values(tmp_path: Path) -> None:
    password_marker = "fake-inline-password-marker"
    token_marker = "fake-token-marker"
    key_marker = "fake-api-key-marker"
    block_marker = "FAKE-BEGIN-KEY-MARKER"
    data = _base()
    data["mail"] = {"password": password_marker}
    data["token"] = token_marker
    data["mailbox"] = _mailbox()
    data["mailbox"]["Api_Key"] = key_marker
    data["person"]["label"] = _block(block_marker)
    problems = _problems(tmp_path, data)
    text = "\n".join(problems)
    assert f"mail.password: {_PASSWORD_SENTENCE}" in problems
    assert f"token: {_TOKEN_SENTENCE}" in problems
    assert f"mailbox.Api_Key: {_KEY_SENTENCE}" in problems
    assert f"person.label: {_BLOCK_SENTENCE}" in problems
    for marker in (password_marker, token_marker, key_marker, block_marker):
        assert marker not in text
    assert "-----BEGIN" not in text
