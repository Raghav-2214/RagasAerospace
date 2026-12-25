"""Send contact submissions through Resend from the server."""

import json
import logging
import os
from email.utils import parseaddr
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)


def contact_configuration():
    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    sender = os.environ.get("RESEND_FROM_EMAIL", "").strip() or "Ragas Aerospace <website@ragasgroups.com>"
    recipient = os.environ.get("CONTACT_TO_EMAIL", "").strip() or "ceo@ragasgroups.com"
    for label, address in (("sender", sender), ("recipient", recipient)):
        parsed = parseaddr(address)[1]
        if "@" not in parsed or any(c in address for c in "\r\n"):
            logger.error("Invalid Resend contact %s configuration", label)
            raise RuntimeError("Contact email is not configured.")
    if not api_key:
        logger.error("RESEND_API_KEY is missing")
        raise RuntimeError("Contact email is not configured.")
    return api_key, sender, recipient


def deliver_contact(data: dict) -> None:
    fields = {}
    for key in ("name", "email", "org", "topic", "msg"):
        value = data.get(key, "")
        if not isinstance(value, str):
            raise ValueError("Please check your contact details.")
        fields[key] = value.strip()
    name, email, org, topic, message = (fields[k] for k in ("name", "email", "org", "topic", "msg"))
    if not name or not message or not topic or len(name) > 120 or len(org) > 200 or len(topic) > 120 or len(message) > 10000:
        raise ValueError("Please complete the required fields within the allowed lengths.")
    if len(email) > 254 or parseaddr(email)[1] != email or "@" not in email or any(c.isspace() for c in email):
        raise ValueError("Please enter a valid email address.")
    if any(c in name + email + topic for c in "\r\n"):
        raise ValueError("Please enter single-line contact details.")

    api_key, sender, recipient = contact_configuration()
    payload = {
        "from": sender,
        "to": [recipient],
        "reply_to": email,
        "subject": f"[Ragas Aerospace] {topic} — {name}",
        "text": f"Name: {name}\nEmail: {email}\nOrganisation: {org or 'Not provided'}\nTopic: {topic}\n\n{message}",
    }
    request = Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=12) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError("Email delivery is temporarily unavailable.")
    except HTTPError as exc:
        logger.error("Resend rejected contact email with HTTP %s", exc.code)
        raise RuntimeError("Email delivery is temporarily unavailable.") from exc
    except (URLError, TimeoutError) as exc:
        logger.error("Resend contact request failed: %s", type(exc).__name__)
        raise RuntimeError("Email delivery is temporarily unavailable.") from exc
