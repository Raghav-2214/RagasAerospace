"""Send contact submissions through Resend from the server."""

import json
import os
from email.utils import parseaddr
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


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

    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Contact email is not configured.")
    sender = os.environ.get("RESEND_FROM_EMAIL", "") or "Ragas Aerospace <website@ragasgroups.com>"
    recipient = os.environ.get("CONTACT_TO_EMAIL", "") or "ceo@ragasgroups.com"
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
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError("Email delivery is temporarily unavailable.") from exc
