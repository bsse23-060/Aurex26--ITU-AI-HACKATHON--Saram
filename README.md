# Aurex26 ITU AI Hackathon — Smart Adaptive LMS

[Launch the browser demo](https://bsse23-060.github.io/Aurex26--ITU-AI-HACKATHON--Saram/)

An academic prototype of an adaptive learning management system with a React frontend and FastAPI backend. The online demo implements the project's Bayesian knowledge tracing and lightweight spaced repetition algorithms with synthetic inputs. It does not deploy the backend, accounts, database, or external AI services.

## Local application
Use Python 3.11 and Node.js. In separate terminals:

```sh
cd backend
python -m venv .venv
# Activate the environment for your shell.
pip install -r requirements.txt
uvicorn app.main:app --reload
```

```sh
cd frontend
npm ci
npm run dev
```

Review backend environment variables in app/config.py. Development generates a temporary JWT secret unless explicitly configured, so restarting invalidates sessions. Production must explicitly set ENVIRONMENT=production and JWT_SECRET (at least 32 characters), configure a fresh database, and provision accounts separately. Do not reuse the development demo database. External AI providers require their own permitted configuration. The included demo credentials are for local development only. Never publish environment files, model data, or probe files.

## Verification
From the repository root, run `python -m unittest discover -s tests` with Python and Node.js installed. The browser algorithms are compared against their Python implementations. For the frontend, use `npm run build` from frontend. Full backend AI inference requires the configured providers and is not part of the hosted demo.

### Quality note (December 2026)

Repeated review ratings are capped at a 3,650-day horizon in the Python and browser scheduler, preventing unrealistic interval growth and date overflow. Automated checks cover the cap and Forgot reset. This is a heuristic learning model, not validated learner assessment; a future extension could calibrate against a consented anonymized dataset.

Optional mobile-browser regression: install Playwright with python -m pip install playwright and python -m playwright install chromium, then run python tests/browser_smoke.py.

The browser mastery experiment supports replaying up to 100 C/I observations from the initial mastery estimate, with correctness totals and the last 12 observations. A malformed sequence is rejected without replacing the current session. This is synthetic decision-support and does not persist student records or imply validated mastery. Test it with `node --test tests/engine.test.mjs` and the browser smoke test.

### Native authentication boundary

The native backend rejects passwords longer than bcrypt's 72 UTF-8-byte input limit before hashing or authentication, and the frontend exposes that limit. Existing accounts originally created with an overlength password should be reset by the administrator before real use; no migration or reset is performed automatically. Run `python tests/auth_api_smoke.py` after installing the backend dependencies for an isolated SQLite API smoke test (no model loading or providers); normal quality tests cover the byte-length boundary without backend dependencies.
