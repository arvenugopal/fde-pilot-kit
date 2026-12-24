import datetime
import http.server
import ipaddress
import os
import socket
import ssl
import subprocess
import sys
import threading
from pathlib import Path

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

import netcheck

PEM = serialization.Encoding.PEM


def certificate(subject, issuer, key, sign_key, is_ca):
    now = datetime.datetime.now(datetime.timezone.utc)
    names = [x509.DNSName("localhost"),
             x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
    public = key.public_key()
    return (
        x509.CertificateBuilder()
        .subject_name(subject).issuer_name(issuer).public_key(public)
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=1))
        .add_extension(x509.BasicConstraints(is_ca, None), critical=True)
        .add_extension(x509.SubjectAlternativeName(names), False)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(public),
                       False)
        .add_extension(
            x509.AuthorityKeyIdentifier.from_issuer_public_key(
                sign_key.public_key()), False)
        .add_extension(x509.KeyUsage(
            digital_signature=True, content_commitment=False,
            key_encipherment=False, data_encipherment=False,
            key_agreement=False, key_cert_sign=is_ca, crl_sign=is_ca,
            encipher_only=False, decipher_only=False), critical=True)
        .sign(sign_key, hashes.SHA256()))


def name(text):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, text)])


class Hello(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *args):
        pass


@pytest.fixture(scope="module")
def inspected(tmp_path_factory):
    """A server whose certificate comes from a company proxy CA."""
    folder: Path = tmp_path_factory.mktemp("tls")
    ca_key, key = (ec.generate_private_key(ec.SECP256R1()) for _ in "ab")
    ca_name = name("Example Corp Proxy CA")
    ca = certificate(ca_name, ca_name, ca_key, ca_key, True)
    leaf = certificate(name("localhost"), ca_name, key, ca_key, False)
    (folder / "ca.pem").write_bytes(ca.public_bytes(PEM))
    (folder / "leaf.pem").write_bytes(leaf.public_bytes(PEM))
    (folder / "key.pem").write_bytes(key.private_bytes(
        PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Hello)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(folder / "leaf.pem", folder / "key.pem")
    server.socket = context.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.server_port, str(folder / "ca.pem")
    server.shutdown()


def names(steps):
    return [(step.name, step.ok) for step in steps]


def test_company_ca_missing_then_added(inspected):
    port, ca_file = inspected
    before = netcheck.run_checks("127.0.0.1", port)
    assert names(before) == [("dns", True), ("tcp", True), ("tls", False)]
    assert "Example Corp Proxy CA" in before[-1].detail
    after = netcheck.run_checks("127.0.0.1", port, ca_file=ca_file)
    assert all(step.ok for step in after)
    assert after[-1].detail == "status 404"


def test_command_line(inspected):
    port, ca_file = inspected
    command = [sys.executable, str(Path(netcheck.__file__)), "127.0.0.1",
               str(port)]
    failed = subprocess.run(command, capture_output=True, text=True).stdout
    works = subprocess.run(command + [ca_file], capture_output=True,
                           text=True).stdout
    assert "FAILED" in failed and "FAILED" not in works
    if "SAVE_OUTPUT" in os.environ:  # the text shown in the book
        port_text = str(port)
        text = (f"$ python netcheck.py 127.0.0.1 {port_text}\n{failed}\n"
                f"$ python netcheck.py 127.0.0.1 {port_text} "
                f"company-ca.pem\n{works}")
        Path(__file__).with_name("out_netcheck.txt").write_text(text)


def test_closed_port():
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    steps = netcheck.run_checks("127.0.0.1", port, timeout_s=1)
    assert names(steps) == [("dns", True), ("tcp", False)]
    assert "ConnectionRefusedError" in steps[-1].detail


def test_silent_drop_is_a_timeout(monkeypatch):
    def drop(*args, **kwargs):
        raise TimeoutError("timed out")
    monkeypatch.setattr(socket, "create_connection", drop)
    assert "TimeoutError" in netcheck.check_tcp("10.0.0.9", 443, 1).detail


@pytest.mark.parametrize("host", ["no-such-host.invalid", "x" * 300, "a..b"])
def test_bad_names(host):
    steps = netcheck.run_checks(host, timeout_s=1)
    assert names(steps) == [("dns", False)]


def test_public_and_private(monkeypatch):
    def fake(*args, **kwargs):
        return [(2, 1, 6, "", ("8.8.8.8", 0)), (2, 1, 6, "", ("10.0.0.5", 0)),
                (2, 1, 6, "", ("10.0.0.5", 0))]
    monkeypatch.setattr(socket, "getaddrinfo", fake)
    detail = netcheck.check_dns("api.example.com").detail
    assert detail == "10.0.0.5 (private), 8.8.8.8 (public)"
