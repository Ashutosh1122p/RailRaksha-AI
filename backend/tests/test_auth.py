"""Login aur role permissions, in-memory SQLite par."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models as m
from app.core.security import hash_password, verify_password
from app.database.connection import Base, get_db
from app.main import app


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    make = sessionmaker(bind=engine, expire_on_commit=False)
    with make() as db:
        for name, role in (("plan", "PLANNER"), ("officer", "OFFICER"), ("boss", "ADMIN")):
            db.add(m.User(username=name, role=role, password_hash=hash_password("secret-pass")))
        db.commit()

    def override():
        with make() as db:
            yield db

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def login(client, name, password="secret-pass"):
    return client.post("/api/auth/login", json={"username": name, "password": password})


def auth(client, name):
    return {"Authorization": "Bearer " + login(client, name).json()["token"]}


def test_password_is_hashed():
    stored = hash_password("secret-pass")
    assert "secret-pass" not in stored
    assert verify_password("secret-pass", stored) and not verify_password("other", stored)


def test_every_api_route_needs_login(client):
    public = {"/api/auth/login", "/api/auth/logout"}
    for path, methods in app.openapi()["paths"].items():
        if not path.startswith("/api/") or path in public:
            continue
        url = path.replace("{batch_id}", "1").replace("{train_number}", "T1")
        for method in methods:
            assert client.request(method, url).status_code == 401, f"{method} {path}"


def test_roles(client):
    decide = {"block_code": "none", "decision": "APPROVED"}
    assert client.post("/api/approvals/decide", json=decide, headers=auth(client, "plan")).status_code == 403
    assert client.post("/api/approvals/decide", json=decide, headers=auth(client, "officer")).status_code == 404
    run = {"version_code": "none"}
    assert client.post("/api/optimizer/run", json=run, headers=auth(client, "officer")).status_code == 403
    assert client.post("/api/optimizer/run", json=run, headers=auth(client, "plan")).status_code == 404
    assert client.post("/api/optimizer/run", json=run, headers=auth(client, "boss")).status_code == 404


def test_logout_ends_session(client):
    headers = auth(client, "plan")
    assert client.get("/api/auth/me", headers=headers).json() == {"username": "plan", "role": "PLANNER"}
    client.post("/api/auth/logout", headers=headers)
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_lock_after_five_wrong_passwords(client):
    for _ in range(5):
        assert login(client, "plan", "wrong").status_code == 401
    assert login(client, "plan").status_code == 429
    assert login(client, "nobody").status_code == 401
