"""Find the network layer that is broken: DNS, TCP, TLS or HTTP."""
import http.client
import ipaddress
import socket
import ssl
import sys
from dataclasses import dataclass

from cryptography import x509


# [region step]
@dataclass(frozen=True)
class Step:
    name: str
    ok: bool
    detail: str


def check_dns(host: str) -> Step:
    try:
        found = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError) as error:
        return Step("dns", False, str(error))
    ips = sorted({entry[4][0] for entry in found})
    kinds = [f"{ip} (private)" if ipaddress.ip_address(ip).is_private
             else f"{ip} (public)" for ip in ips]
    return Step("dns", True, ", ".join(kinds))


def check_tcp(host: str, port: int, timeout_s: float) -> Step:
    try:
        socket.create_connection((host, port), timeout_s).close()
    except OSError as error:  # refused, or a timeout
        return Step("tcp", False, f"{type(error).__name__} on {port}")
    return Step("tcp", True, f"port {port} is open")
# [end step]


# [region tls]
def seen_issuer(host: str, port: int, timeout_s: float) -> str:
    """Who signed the certificate? Sends no data. For diagnosis only."""
    try:
        pem = ssl.get_server_certificate((host, port), timeout=timeout_s)
    except OSError as error:
        return f"unknown ({type(error).__name__})"
    cert = x509.load_pem_x509_certificate(pem.encode())
    return cert.issuer.rfc4514_string()


def check_tls(host: str, port: int, timeout_s: float,
              ca_file: str | None) -> Step:
    context = ssl.create_default_context(cafile=ca_file)
    try:
        with socket.create_connection((host, port), timeout_s) as raw:
            with context.wrap_socket(raw, server_hostname=host) as tls:
                return Step("tls", True, tls.version() or "")
    except ssl.SSLCertVerificationError as error:
        reason = error.verify_message
        issuer = seen_issuer(host, port, timeout_s)
        return Step("tls", False, f"{reason}\n{'':13}signed by {issuer}")
    except OSError as error:
        return Step("tls", False, f"{type(error).__name__}: {error}")
# [end tls]


# [region http]
def check_http(host: str, port: int, timeout_s: float,
               ca_file: str | None) -> Step:
    context = ssl.create_default_context(cafile=ca_file)
    connection = http.client.HTTPSConnection(
        host, port, timeout=timeout_s, context=context)
    try:
        connection.request("GET", "/")
        status = connection.getresponse().status
        # Any answer, also 401 or 404, proves that the network path works.
        return Step("http", True, f"status {status}")
    except (OSError, http.client.HTTPException) as error:
        return Step("http", False, f"{type(error).__name__}: {error}")
    finally:
        connection.close()
# [end http]


# [region run]
def run_checks(host: str, port: int = 443, timeout_s: float = 5,
               ca_file: str | None = None) -> list[Step]:
    """Stop at the first broken layer."""
    checks = [
        lambda: check_dns(host),
        lambda: check_tcp(host, port, timeout_s),
        lambda: check_tls(host, port, timeout_s, ca_file),
        lambda: check_http(host, port, timeout_s, ca_file),
    ]
    steps: list[Step] = []
    for check in checks:
        steps.append(check())
        if not steps[-1].ok:
            break
    return steps
# [end run]


def show(steps: list[Step]) -> str:
    return "\n".join(f"{step.name:<5}{'ok' if step.ok else 'FAILED':<8}"
                     f"{step.detail}" for step in steps)


if __name__ == "__main__":  # netcheck.py HOST PORT [CA_FILE]
    host_arg, port_arg, *rest = sys.argv[1:]
    print(show(run_checks(host_arg, int(port_arg),
                          ca_file=rest[0] if rest else None)))
