# The Little Bouquet Studio

A multi-screen Flask application for creating, saving and sharing illustrated digital bouquets.

## Features
- Seven-stage creator flow: welcome, garden, arranging, wrapping, personal touches, preview and export.
- Twenty original, species-specific SVG botanical illustrations.
- Colour variants, 5–8 variety limit, 20-stem limit, automatic arrangement, pointer-based manual repositioning, size and rotation controls.
- Ten wrapping designs, note editor, four background palettes, six gradients, greenery and subtle decorative sparkles.
- SQLite persistence and cryptographically random 96-bit public IDs.
- Account-free recipient route with saved configuration, flower detail modal, enlarged note and touch-friendly panning.
- SVG preview download, copy link and native share where supported.

## Run locally
Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

The database is created automatically at `instance/bouquets.sqlite3`.

## Deployment
Deploy with a Python 3.11+ WSGI host (for example Gunicorn on a Linux host). Set:
- `SECRET_KEY` to a long random secret.
- `DATABASE_PATH` to a persistent writable disk path (SQLite must survive restarts).
- Run `gunicorn 'app:create_app()'` (install `gunicorn` in the deployment environment).

Set the public domain/HTTPS in your hosting provider. Share URLs are generated from the incoming request's host, so configure trusted-host/proxy handling correctly at the host. For multiple application instances, use a shared database service rather than a local SQLite file.

## Notes and limitations
- Flower SVGs are original scalable vector artwork generated for this project; they are illustrative rather than photorealistic hand-painted assets.
- The downloadable preview is SVG. It retains vector quality and can be converted to PNG by an image editor or browser.
- The browser share API and clipboard require a secure context (HTTPS) or localhost.
- The creator uses an in-memory draft while the session is being edited; exported bouquets are saved persistently in SQLite. The share URL itself is the durable cross-device source of truth.
- Public bouquets are intentionally accessible to anyone with the unguessable link. Do not put sensitive/private information in a note.
- For production, change the default secret, use HTTPS, configure backups, and add rate limiting / abuse controls.

## Free deployment (Render + Neon)

This project supports both local SQLite and hosted PostgreSQL. For a free hosted deployment, use Render for the Flask web service and Neon for PostgreSQL so saved bouquets are not stored on Render's temporary filesystem.

1. Create a free PostgreSQL project at https://neon.com/ and copy its connection string. Use the pooled connection string if Neon offers one.
2. Put the contents of this project folder (not the ZIP file itself) in the root of a GitHub repository.
3. In Render, choose **New > Blueprint** and connect the GitHub repository containing `render.yaml`.
4. When prompted, provide `DATABASE_URL` using the Neon connection string. Render will generate `SECRET_KEY` from the Blueprint configuration.
5. Deploy. Check `https://YOUR-SERVICE.onrender.com/health`; it should return `{"status":"ok"}`.

Render's free web service may sleep after inactivity, so the first visit can take around a minute. Neon Free compute also scales to zero when idle; the database data remains stored. Free services have usage limits and are intended for hobby/testing use, not guaranteed production uptime. Never commit database connection strings or secret keys to GitHub.
