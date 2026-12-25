import io
import unittest
from urllib.error import HTTPError
from unittest.mock import patch

from backend.contact_mail import deliver_contact


class ContactMailTests(unittest.TestCase):
    @patch.dict("os.environ", {"RESEND_API_KEY": "test", "RESEND_FROM_EMAIL": "website@ragasgroups.com"})
    @patch("backend.contact_mail.urlopen")
    def test_provider_error_logs_only_error_name(self, send):
        send.side_effect = HTTPError(
            "https://api.resend.com/emails", 403, "Forbidden", {},
            io.BytesIO(b'{"name":"validation_error","message":"Domain is not verified. Private details"}'),
        )
        data = {"name": "Test", "email": "test@example.com", "topic": "Pilot", "msg": "Hello"}
        with self.assertLogs("backend.contact_mail", level="ERROR") as logs:
            with self.assertRaises(RuntimeError):
                deliver_contact(data)
        self.assertIn("403 (validation_error, domain_unverified, json)", logs.output[0])
        self.assertNotIn("private details", logs.output[0])
        request = send.call_args.args[0]
        self.assertEqual(request.get_header("User-agent"), "RagasAerospace/1.0")


if __name__ == "__main__":
    unittest.main()
