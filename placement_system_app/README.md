Placement System App (minimal scaffold)

Run locally

1. Create a virtualenv and install deps:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r placement_system_app/requirements.txt
```

2. Run the app:

```bash
python placement_system_app/app.py
```

Configuration

- Edit `placement_system_app/config.py` or set env vars: `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `SECRET_KEY`.

Notes

- This is a minimal scaffold. Implement real auth, validation and DB schema before production.
