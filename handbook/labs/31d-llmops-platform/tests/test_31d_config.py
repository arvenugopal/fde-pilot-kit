"""Lab 1 and 6: settings are checked at start-up."""

import hashlib

import pytest
import yaml
from track31d_service.config import DEFAULT_CONFIG, ConfigError, Settings


def write(tmp_path, raw):
    path = tmp_path / "gw.yaml"
    path.write_text(yaml.safe_dump(raw))
    return str(path)


def base():
    return yaml.safe_load(DEFAULT_CONFIG.read_text())


def test_default_config_loads(env):
    s = Settings.from_env(env)
    assert set(s.teams) == {"payments", "hr-bot", "search"}
    assert s.routes["chat-small"].chain == ("flaky-cheap", "fast-small")
    assert s.log_prompts is False


def test_admin_key_hash_is_required(env):
    env.pop("GATEWAY_ADMIN_KEY_SHA256")
    with pytest.raises(ConfigError, match="ADMIN_KEY"):
        Settings.from_env(env)


def test_every_problem_is_listed(env, tmp_path):
    raw = base()
    raw["routes"]["chat-small"]["chain"] = ["nope"]
    raw["teams"]["hr-bot"]["models"] = ["gpt-9"]
    raw["teams"]["search"]["burst"] = 0
    env["GATEWAY_CONFIG"] = write(tmp_path, raw)
    with pytest.raises(ConfigError) as err:
        Settings.from_env(env)
    msg = str(err.value)
    assert "route chat-small" in msg and "team hr-bot" in msg
    assert "burst must be > 0" in msg


def test_duplicate_key_is_refused(env, tmp_path):
    raw = base()
    raw["teams"]["search"]["key_sha256"] = \
        raw["teams"]["payments"]["key_sha256"]
    env["GATEWAY_CONFIG"] = write(tmp_path, raw)
    with pytest.raises(ConfigError, match="used twice"):
        Settings.from_env(env)


def test_unknown_provider_field_is_refused(env, tmp_path):
    raw = base()
    raw["providers"]["fast-small"]["latency"] = 5
    env["GATEWAY_CONFIG"] = write(tmp_path, raw)
    with pytest.raises(ConfigError, match="fast-small"):
        Settings.from_env(env)


@pytest.mark.parametrize("name,value", [
    ("GATEWAY_LOG_PROMPTS", "yes"), ("GATEWAY_LOG_LEVEL", "LOUD"),
    ("GATEWAY_MAX_BODY_CHARS", "ten")])
def test_bad_env_values(env, name, value):
    env[name] = value
    with pytest.raises(ConfigError, match=name):
        Settings.from_env(env)


def test_ollama_can_be_switched_on(env):
    env["GATEWAY_ENABLE_OLLAMA"] = "true"
    assert Settings.from_env(env).providers["local-ollama"].enabled


def test_no_plain_key_in_the_config():
    text = DEFAULT_CONFIG.read_text()
    assert "gw-payments-demo" not in text
    digest = hashlib.sha256(b"gw-payments-demo").hexdigest()
    assert digest in text.replace("\n      ", " ")
