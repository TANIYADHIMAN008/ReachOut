
"""Founder email discovery.

Generates possible email patterns and checks domain MX records.
SMTP recipient probing is optional, unreliable, and disabled by default.

IMPORTANT:
- An MX record only indicates domain mail routing.
- Pattern scores are heuristic estimates, not verified probabilities.
- No emails are sent by this module.
"""

import random
import re
import smtplib
import string
import unicodedata

PATTERNS = [
    ("{f}", 0.30),
    ("{f}.{l}", 0.27),
    ("{f}{l}", 0.12),
    ("{f}{l0}", 0.08),
    ("{f0}{l}", 0.08),
    ("{f0}.{l}", 0.06),
    ("{l}", 0.04),
    ("{f}_{l}", 0.05),
]


def _clean(value):
    """Convert a name into lowercase ASCII letters."""
    value = unicodedata.normalize("NFKD", str(value))
    value = value.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", value.lower())


def _valid_domain(domain):
    """Basic domain validation."""
    if not isinstance(domain, str):
        return False

    domain = domain.strip().lower()

    if len(domain) > 253 or "." not in domain:
        return False

    labels = domain.split(".")

    return all(
        label
        and len(label) <= 63
        and re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?", label)
        for label in labels
    )


def candidates(full_name, domain):
    """Generate possible email addresses from common naming patterns."""
    if not full_name or not _valid_domain(domain):
        return []

    parts = str(full_name).strip().split()

    if not parts:
        return []

    first = _clean(parts[0])
    last = _clean(parts[-1]) if len(parts) > 1 else ""

    if not first:
        return []

    domain = domain.strip().lower()
    results = []
    seen = set()

    for pattern, estimate in PATTERNS:
        if "{l" in pattern and not last:
            continue

        address = (
            pattern.format(
                f=first,
                l=last,
                f0=first[:1],
                l0=last[:1],
            )
            + "@"
            + domain
        )

        if address in seen:
            continue

        seen.add(address)

        results.append({
            "email": address,
            "pattern": pattern,
            "prior": estimate,
            "confidence_label": "heuristic_estimate",
            "verified": False,
        })

    return results


def mx_host(domain):
    """Return the preferred MX server, or None if unavailable."""
    if not _valid_domain(domain):
        return None

    try:
        import dns.resolver

        records = dns.resolver.resolve(
            domain.strip().lower(),
            "MX",
            lifetime=5,
        )

        records = sorted(records, key=lambda record: record.preference)

        if not records:
            return None

        return str(records[0].exchange).rstrip(".")

    except Exception:
        return None


def probe(addr, mx, helo="verify.example.com", timeout=10):
    """
    Optional SMTP recipient probe.

    This does not send a message.
    Results are not definitive proof of mailbox existence.
    """
    if not addr or not mx:
        return "unknown"

    try:
        with smtplib.SMTP(mx, 25, timeout=timeout) as server:
            server.helo(helo)
            server.mail("check@" + helo)

            code, _ = server.rcpt(addr)

            if code in (250, 251):
                return "accepted"

            if code in (550, 551, 553):
                return "rejected"

            return "unknown"

    except Exception:
        return "unknown"


def is_catch_all(domain, mx):
    """Check whether a random address appears to be accepted."""
    random_name = "".join(
        random.choices(string.ascii_lowercase, k=14)
    )

    random_address = random_name + "@" + domain

    return probe(random_address, mx) == "accepted"


def find(full_name, domain, smtp=False):
    """
    Discover candidate email addresses.

    smtp=False is the default.
    No email is ever sent.
    """
    domain = str(domain).strip().lower() if domain else ""

    if not _valid_domain(domain):
        return {
            "domain": domain,
            "mx": None,
            "status": "invalid_domain",
            "mailbox_verified": False,
            "catch_all": None,
            "candidates": [],
        }

    mx = mx_host(domain)
    possible_addresses = candidates(full_name, domain)

    if not mx:
        return {
            "domain": domain,
            "mx": None,
            "status": "no_mail_server",
            "mailbox_verified": False,
            "catch_all": None,
            "candidates": [],
        }

    result = {
        "domain": domain,
        "mx": mx,
        "status": "domain_mx_found",
        "mailbox_verified": False,
        "catch_all": None,
        "candidates": possible_addresses,
    }

    # Optional SMTP probing.
    # Disabled by default because many providers block or
    # deliberately obscure recipient verification.
    if smtp:
        catch_all = is_catch_all(domain, mx)
        result["catch_all"] = catch_all

        for candidate in possible_addresses:
            candidate["smtp"] = probe(candidate["email"], mx)

        if catch_all:
            result["status"] = "catch_all_unverifiable"
        else:
            result["status"] = "smtp_probed_unverified"

            result["candidates"] = [
                candidate
                for candidate in possible_addresses
                if candidate["smtp"] != "rejected"
            ]

    # Highest pattern estimate first.
    result["candidates"].sort(
        key=lambda candidate: -candidate["prior"]
    )

    return result
