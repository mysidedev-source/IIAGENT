# Backend

Initial FastAPI service scaffold.

## Local setup

From the repository root:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8080
```

Check:

- `GET http://127.0.0.1:8080/health/live`
- `GET http://127.0.0.1:8080/health/ready`

This scaffold does not connect to Rust, AI providers, a database or RCON yet. Enforcement is not implemented.
