# Ragas Aerospace

The deployed website is the single page at `public/index.html`. Its styles, scripts, models, fonts and media live alongside it in `public/`. Vercel serves this directory directly using `vercel.json`.

## Contact form

The page posts to `/api/contact`. On Vercel, `api/contact.py` handles the request. The existing Render FastAPI service also exposes `POST /api/contact`. Both use `backend/contact_mail.py` for delivery. The sender's email is used as the reply address.

Configure these environment variables on the platform serving the endpoint. Vercel and Render have separate environment settings.

| Variable | Purpose |
| --- | --- |
| `SMTP_HOST` | SMTP server hostname |
| `SMTP_PORT` | SMTP port, normally 587 or 465 |
| `SMTP_USER` | SMTP username |
| `SMTP_PASSWORD` | SMTP password or provider app password |
| `SMTP_FROM` | Sender address, defaults to `SMTP_USER` |
| `CONTACT_TO_EMAIL` | Recipient, defaults to `ceo@ragasgroups.com` |

The form reports delivery errors and offers a copy option. Configure SMTP before using the live form. A successful response means the SMTP server accepted the message.

## Deployment and local checks

Deploy the repository root to Vercel. The output directory is `public`. Set the SMTP variables in the Vercel project for the relevant deployment environment. The Render service remains configured by `render.yaml` and retains its existing database and API settings. Its contact endpoint uses the same SMTP variables.

To preview the static page locally, run `python -m http.server 8080 --directory public` and open `http://localhost:8080`. A static server alone cannot process form submissions. Use a Vercel development deployment or the Render API with an appropriately routed local endpoint to test delivery.

Run the mail unit tests from the repository root with `python -m unittest tests.test_contact_mail`.
