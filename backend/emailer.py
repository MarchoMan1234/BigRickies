import os
import re
import ipaddress
import logging
import httpx
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

EMAIL_BASE_URL = "https://integrations.emergentagent.com"

_SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "goo.gl", "rebrand.ly")
_CRED_ASK = ("reply with your password", "reply with the code", "send your password", "cvv",
             "send us your password", "enter your password below", "confirm your card number",
             "your full card number", "seed phrase", "recovery phrase", "verify your card",
             "social security number", "confirm your bank details")
_HOSTISH = re.compile(r"\b(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,})", re.I)


def _host_ok(host: str) -> bool:
    if not host or "xn--" in host:
        return False
    try:
        ipaddress.ip_address(host)
        return False
    except ValueError:
        pass
    return not any(host == s or host.endswith("." + s) for s in _SHORTENERS)


def _same_site(shown: str, real: str) -> bool:
    return shown == real or real.endswith("." + shown) or shown.endswith("." + real)


class _EmailScan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.urls, self.anchors = set(), [], []
        self._href, self._text = None, []

    def handle_starttag(self, tag, attrs):
        self.tags.add(tag.lower())
        self.urls += [v for k, v in attrs if k.lower() in ("href", "src") and v]
        if tag.lower() == "a":
            self._href = dict((k.lower(), v) for k, v in attrs).get("href")
            self._text = []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self._href is not None:
            self.anchors.append((self._href, "".join(self._text)))
            self._href, self._text = None, []


def _assert_safe_email(subject: str, html: str) -> None:
    scan = _EmailScan()
    scan.feed(html)
    if scan.tags & {"form", "input", "textarea", "select"}:
        raise ValueError("No forms or input fields in email (G2)")
    body = f"{subject}\n{html}".lower()
    for p in _CRED_ASK:
        if p in body:
            raise ValueError(f"Email asks the recipient for credentials: {p!r} (G2)")
    for url in scan.urls:
        low = url.strip().lower()
        if low.startswith(("mailto:", "tel:", "cid:", "#")):
            continue
        if not low.startswith("https://"):
            raise ValueError(f"Email links/assets must be absolute https: {url!r} (G3)")
        host = urlparse(low).hostname or ""
        if not _host_ok(host) or urlparse(low).username is not None:
            raise ValueError(f"Shortened, numeric-host or credential-bearing URL: {url!r} (G3)")
    for href, text in scan.anchors:
        real = urlparse(href.strip().lower()).hostname or ""
        if not real:
            continue
        for m in _HOSTISH.finditer(text):
            if not _same_site(m.group(1).lower(), real):
                raise ValueError(f"Anchor text {m.group(1)!r} ≠ real link host {real!r} (G3)")


async def send_email(*, to: str, subject: str, html: str, reply_to: str | None = None) -> str | None:
    _assert_safe_email(subject, html)
    from_name = os.environ["EMAIL_FROM_NAME"]
    payload = {"to": [to], "subject": subject, "html": html, "from_name": from_name}
    if reply_to:
        payload["contact_email"] = reply_to
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(f"{EMAIL_BASE_URL}/api/v1/email/send", headers={"X-Email-Key": os.environ["EMERGENT_EMAIL_KEY"]}, json=payload)
    resp.raise_for_status()
    return resp.json().get("id")


def quote_notification_html(q: dict) -> str:
    from_name = escape(os.environ["EMAIL_FROM_NAME"])
    rows = [
        ("Name", q.get("name")),
        ("Phone", q.get("phone")),
        ("Email", q.get("email") or "—"),
        ("Suburb", q.get("suburb")),
        ("Service", q.get("service")),
        ("Property", q.get("property_type")),
        ("Message", q.get("message") or "—"),
        ("Ref", (q.get("id") or "")[:8].upper()),
    ]
    tr = "".join(
        f'<tr><td style="padding:8px 12px;color:#94a3b8;font-size:13px;white-space:nowrap;vertical-align:top">{escape(str(k))}</td>'
        f'<td style="padding:8px 12px;color:#f8fafc;font-size:14px">{escape(str(v))}</td></tr>'
        for k, v in rows
    )
    phone = escape(str(q.get("phone") or ""))
    return (
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0a0f1d;padding:24px;font-family:Arial,sans-serif">'
        '<tr><td align="center">'
        '<table role="presentation" width="560" cellpadding="0" cellspacing="0" style="background:#161f33;border-radius:12px;overflow:hidden">'
        f'<tr><td style="background:#1b72d9;padding:18px 24px;color:#fff;font-size:20px;font-weight:bold">New quote request — {from_name}</td></tr>'
        f'<tr><td style="padding:20px 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{tr}</table></td></tr>'
        f'<tr><td style="padding:0 24px 24px"><a href="tel:{phone}" style="display:inline-block;background:#f59e0b;color:#1a1305;font-weight:bold;text-decoration:none;padding:12px 20px;border-radius:8px">Call {phone}</a></td></tr>'
        f'<tr><td style="padding:0 24px 20px;color:#64748b;font-size:12px">Sent by {from_name}. This lead is also saved in your admin portal.</td></tr>'
        '</table></td></tr></table>'
    )
