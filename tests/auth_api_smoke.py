"""Optional local Auth API smoke. Needs backend's core FastAPI/Auth dependencies.
Creates a disposable SQLite DB, avoids startup model loading or providers.
Run from repo root: python tests/auth_api_smoke.py
"""
import os
from pathlib import Path
import secrets
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))

with tempfile.TemporaryDirectory() as temp:
    os.environ.update(
        DATABASE_URL="sqlite:///"+str(Path(temp)/"auth.sqlite"),
        ENVIRONMENT="production",
        JWT_SECRET=secrets.token_urlsafe(48),
        GEMINI_API_KEY="",
        GROQ_API_KEY="",
        ELEVENLABS_API_KEY="",
    )
    from app.main import app
    from app.database import init_db
    from fastapi.testclient import TestClient
    init_db()
    # Not using the lifespan: no serialization, indexing or model warmup.
    client=TestClient(app)
    assert client.get('/api/health').status_code==200
    assert client.get('/api/auth/demo-accounts').status_code==404
    assert client.get('/api/auth/me').status_code==401
    valid={"email":"qa-student@example.com","full_name":"Synthetic QA","password":"é"*36}
    r=client.post('/api/auth/register',json=valid)
    assert r.status_code==200
    assert client.post('/api/auth/register',json=valid).status_code==409
    login={"email":valid["email"],"password":valid["password"]}
    r=client.post('/api/auth/login',json=login)
    assert r.status_code==200
    headers={"Authorization":"Bearer "+r.json()["access_token"]}
    assert client.get('/api/auth/me',headers=headers).status_code==200
    assert client.get('/api/admin/courses',headers=headers).status_code==403
    assert client.get('/api/auth/me',headers={"Authorization":"Bearer invalid"}).status_code==401
    assert client.get('/api/courses/999',headers=headers).status_code==404
    assert client.post('/api/auth/login',json={**login,"password":"wrong-password"}).status_code==401
    for password in ("a"*73,"é"*37,"🔐"*19):
        r=client.post('/api/auth/register',json={**valid,"email":"overlong@example.com","password":password})
        assert r.status_code==422 and "72 UTF-8 bytes" in r.json()["detail"]
        assert password not in r.text
        r=client.post('/api/auth/login',json={**login,"password":password})
        assert r.status_code==422 and "72 UTF-8 bytes" in r.json()["detail"]
        assert password not in r.text
    client.close()
    from app.database import engine
    engine.dispose()
print("Auth API smoke passed with isolated synthetic accounts")
