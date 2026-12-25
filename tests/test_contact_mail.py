import os
import unittest
from unittest.mock import patch

from backend.contact_mail import deliver_contact


class ContactMailTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "name": "Alex",
            "email": "alex@example.com",
            "org": "Example",
            "topic": "Pilot project or demo",
            "msg": "Please contact me.",
        }

    @patch.dict(os.environ, {
        "SMTP_HOST": "mail.example.com",
        "SMTP_PORT": "587",
        "SMTP_USER": "sender@example.com",
        "SMTP_PASSWORD": "test-password",
        "SMTP_FROM": "sender@example.com",
        "CONTACT_TO_EMAIL": "team@example.com",
    })
    @patch("backend.contact_mail.smtplib.SMTP")
    def test_delivers_with_reply_address(self, smtp):
        deliver_contact(self.data)
        connection = smtp.return_value.__enter__.return_value
        smtp.assert_called_once_with("mail.example.com", 587, timeout=15)
        connection.starttls.assert_called_once()
        connection.login.assert_called_once_with("sender@example.com", "test-password")
        mail = connection.send_message.call_args.args[0]
        self.assertEqual(mail["To"], "team@example.com")
        self.assertEqual(mail["Reply-To"], "alex@example.com")
        self.assertIn("Please contact me.", mail.get_content())

    def test_rejects_incomplete_contact(self):
        with self.assertRaises(ValueError):
            deliver_contact({**self.data, "email": ""})

    @patch.dict(os.environ, {"SMTP_HOST": "", "SMTP_USER": "", "SMTP_PASSWORD": ""})
    def test_missing_mail_configuration_fails(self):
        with self.assertRaises(RuntimeError):
            deliver_contact(self.data)


if __name__ == "__main__":
    unittest.main()
