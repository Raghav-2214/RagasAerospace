"""Vercel function for the static site's contact form."""

import json
import logging
from http.server import BaseHTTPRequestHandler

from backend.contact_mail import deliver_contact


class handler(BaseHTTPRequestHandler):
    def respond(self, status, body):
        encoded = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 20000:
                return self.respond(400, {"detail": "Invalid message size."})
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Invalid message.")
            deliver_contact(data)
        except (ValueError, UnicodeError):
            return self.respond(400, {"detail": "Please check your contact details."})
        except Exception:
            logging.exception("Contact delivery failed")
            return self.respond(503, {"detail": "Email delivery is temporarily unavailable."})
        return self.respond(200, {"ok": True})
