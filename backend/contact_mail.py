"""Contact email delivery shared by the Render API and Vercel function."""

import os
import smtplib
from email.message import EmailMessage
from email.utils import parseaddr


def deliver_contact(data: dict) -> None:
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    org = str(data.get("org", "")).strip()
    topic = str(data.get("topic", "")).strip()
    message = str(data.get("msg", "")).strip()
    if not name or not message or not topic or len(name) > 120 or len(org) > 200 or len(topic) > 120 or len(message) > 10000:
        raise ValueError("Please complete the required fields within the allowed lengths.")
    if len(email) > 254 or parseaddr(email)[1] != email or "@" not in email or any(c.isspace() for c in email):
        raise ValueError("Please enter a valid email address.")
    if any(c in name + email + topic for c in "\r\n"):
        raise ValueError("Please enter single-line contact details.")

    host = os.environ.get("SMTP_HOST", "")
    user = os.environ.get("SMTP_USER", "")
    password = os.environ.get("SMTP_PASSWORD", "")
    sender = os.environ.get("SMTP_FROM", "") or user
    recipient = os.environ.get("CONTACT_TO_EMAIL", "") or "ceo@ragasgroups.com"
    if not all((host, user, password, sender, recipient)):
        raise RuntimeError("Contact email is not configured.")
    port = int(os.environ.get("SMTP_PORT", "587") or "587")
    mail = EmailMessage()
    mail["From"] = sender
    mail["To"] = recipient
    mail["Reply-To"] = email
    mail["Subject"] = f"[Ragas Aerospace] {topic} — {name}"
    mail.set_content(f"Name: {name}\nEmail: {email}\nOrganisation: {org or 'Not provided'}\nTopic: {topic}\n\n{message}")
    if port == 465:
        connection = smtplib.SMTP_SSL(host, port, timeout=15)
    else:
        connection = smtplib.SMTP(host, port, timeout=15)
    with connection as smtp:
        if port != 465:
            smtp.starttls()
        smtp.login(user, password)
        smtp.send_message(mail)
