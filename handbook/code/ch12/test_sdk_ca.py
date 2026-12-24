"""Which variable makes each client trust a company CA?"""
import importlib.util
import os
import shutil
import subprocess
import sys

import pytest

from test_netcheck import inspected  # noqa: F401  (a pytest fixture)

CALLS = {
    "openai": "import openai as x; x.OpenAI(api_key='k', timeout=5, "
              "max_retries=0, base_url='{url}/v1').models.list()",
    "anthropic": "import anthropic as x; x.Anthropic(api_key='k', "
                 "timeout=5, max_retries=0, base_url='{url}').models.list()",
    "google.genai": "from google import genai as x; c = x.Client("
                    "api_key='k', http_options=dict(base_url='{url}', "
                    "timeout=5000)); c.models.list()",
    "requests": "import requests as x; "
                "x.get('{url}/', timeout=5).raise_for_status()",
}
IGNORED = ("PROXY", "SSL_CERT", "CA_BUNDLE")


@pytest.mark.parametrize("client, variable", [
    ("openai", "SSL_CERT_FILE"), ("anthropic", "SSL_CERT_FILE"),
    ("google.genai", "SSL_CERT_FILE"), ("requests", "REQUESTS_CA_BUNDLE")])
def test_ca_variable(inspected, client, variable):  # noqa: F811
    if importlib.util.find_spec(client.split(".")[0]) is None:
        pytest.skip(f"{client} is not installed")
    port, ca_file = inspected
    code = CALLS[client].format(url=f"https://localhost:{port}")
    env = {key: value for key, value in os.environ.items()
           if not any(word in key.upper() for word in IGNORED)}
    env["NO_PROXY"] = "localhost"

    def error_text(extra):
        return subprocess.run([sys.executable, "-c", code],
                              env=env | extra, capture_output=True,
                              text=True).stderr
    assert "CERTIFICATE_VERIFY_FAILED" in error_text({})
    # The test server answers every path with 404: the network works.
    assert "404" in error_text({variable: ca_file})


NODE = ("fetch('{url}/').then(r => console.log(r.status))"
        ".catch(e => console.log(e.cause.code))")


@pytest.mark.skipif(shutil.which("node") is None, reason="no Node.js")
def test_node(inspected):  # noqa: F811
    port, ca_file = inspected
    code = NODE.format(url=f"https://localhost:{port}")
    env = {key: value for key, value in os.environ.items()
           if not any(word in key.upper() for word in (*IGNORED, "NODE_"))}

    def output(extra):
        return subprocess.run(["node", "-e", code], env=env | extra,
                              capture_output=True, text=True).stdout.strip()
    assert "VERIFY" in output({})
    assert "VERIFY" in output({"SSL_CERT_FILE": ca_file})
    assert output({"NODE_EXTRA_CA_CERTS": ca_file}) == "404"


DEFAULT_STORE = """
import ssl
import openai, anthropic
from google import genai
clients = [openai.OpenAI(api_key="k")._client,
           anthropic.Anthropic(api_key="k")._client,
           genai.Client(api_key="k")._api_client._httpx_client]
for client in clients:
    context = client._transport._pool._ssl_context
    print(type(context).__module__)
"""


def test_model_sdks_use_the_store_of_the_operating_system():
    """Looks inside the clients, so it only fits the tested versions."""
    for name in ("openai", "anthropic", "google"):
        if importlib.util.find_spec(name) is None:
            pytest.skip(f"{name} is not installed")
    env = {key: value for key, value in os.environ.items()
           if not any(word in key.upper() for word in IGNORED)}
    done = subprocess.run([sys.executable, "-c", DEFAULT_STORE], env=env,
                          capture_output=True, text=True)
    assert done.stdout.split() == ["truststore._api"] * 3, done.stderr
