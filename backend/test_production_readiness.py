import io
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import jwt
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from auth.dependencies import get_current_user
from auth.security import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    hash_password,
    resolve_jwt_algorithm,
    resolve_secret_key,
    verify_password,
)
from database.connection import Base, build_engine, get_db, normalize_database_url
from main import app, parse_cors_origin_regex, parse_cors_origins
from routes import vision as vision_route
from services import member1_client


class ProductionReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls._tmpdir.name) / "test_amrit.db"
        cls.upload_dir = Path(cls._tmpdir.name) / "uploads"
        cls.upload_dir.mkdir(parents=True, exist_ok=True)
        cls._orig_upload_dir = vision_route.UPLOAD_DIR
        vision_route.UPLOAD_DIR = str(cls.upload_dir)

        cls.test_engine = create_engine(
            f"sqlite:///{cls.db_path}",
            connect_args={"check_same_thread": False},
        )
        cls.TestSessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=cls.test_engine,
        )
        Base.metadata.create_all(bind=cls.test_engine)

        def override_get_db():
            db = cls.TestSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        vision_route.UPLOAD_DIR = cls._orig_upload_dir
        app.dependency_overrides.clear()
        cls.test_engine.dispose()
        cls._tmpdir.cleanup()

    def _register_and_login(self, name: str, email: str, password: str) -> dict[str, str]:
        reg = self.client.post(
            "/api/v1/users/register",
            json={"name": name, "email": email, "password": password},
        )
        self.assertEqual(reg.status_code, 200, reg.text)
        login = self.client.post(
            "/api/v1/auth/login",
            data={"username": email, "password": password},
        )
        self.assertEqual(login.status_code, 200, login.text)
        return {"Authorization": f"Bearer {login.json()['access_token']}"}

    def test_database_url_normalization_and_engines(self):
        self.assertEqual(normalize_database_url(None), "sqlite:///./amrit.db")
        self.assertEqual(normalize_database_url("   "), "sqlite:///./amrit.db")
        self.assertEqual(
            normalize_database_url("postgres://user:pass@db.render.com:5432/amrit"),
            "postgresql://user:pass@db.render.com:5432/amrit",
        )
        self.assertEqual(
            normalize_database_url("postgresql://user:pass@db.render.com:5432/amrit"),
            "postgresql://user:pass@db.render.com:5432/amrit",
        )

        sqlite_engine = build_engine("sqlite:///./unused_test.db")
        self.assertEqual(sqlite_engine.dialect.name, "sqlite")
        sqlite_engine.dispose()

        pg_engine = build_engine("postgresql://user:pass@localhost:5432/amrit")
        self.assertEqual(pg_engine.dialect.name, "postgresql")
        self.assertTrue(pg_engine.pool._pre_ping)
        pg_engine.dispose()

    def test_alembic_initial_migration_on_fresh_database(self):
        with tempfile.TemporaryDirectory() as tmp:
            alembic_db = Path(tmp) / "alembic_verify.db"
            alembic_url = f"sqlite:///{alembic_db.as_posix()}"
            alembic_ini = Path(__file__).resolve().parent / "alembic.ini"
            cfg = Config(str(alembic_ini))

            with patch.dict(os.environ, {"DATABASE_URL": alembic_url}):
                command.upgrade(cfg, "head")

            verify_engine = create_engine(alembic_url)
            try:
                tables = set(inspect(verify_engine).get_table_names())
            finally:
                verify_engine.dispose()

            expected = {
                "users",
                "health_records",
                "vaccinations",
                "chat_history",
                "image_analysis",
                "alembic_version",
            }
            self.assertTrue(expected.issubset(tables), f"Missing tables: {expected - tables}")

    def test_security_secret_key_and_jwt(self):
        with self.assertRaises(RuntimeError):
            resolve_secret_key("", production=True)
        with self.assertRaises(RuntimeError):
            resolve_secret_key("your-secure-jwt-secret-key-change-in-production", production=True)
        with self.assertRaises(RuntimeError):
            resolve_secret_key("short-secret", production=True)

        prod_key = resolve_secret_key("a" * 32, production=True)
        self.assertEqual(prod_key, "a" * 32)

        dev_key = resolve_secret_key("", production=False)
        self.assertGreaterEqual(len(dev_key), 32)

        with self.assertRaises(RuntimeError):
            resolve_jwt_algorithm("none")
        self.assertEqual(resolve_jwt_algorithm("hs256"), "HS256")

        hashed = hash_password("StrongPass123!")
        self.assertTrue(verify_password("StrongPass123!", hashed))
        self.assertFalse(verify_password("WrongPass", hashed))

        token = create_access_token(42)
        self.assertEqual(get_current_user(token), 42)

        # Reject tokens missing 'exp' or expired tokens
        token_no_exp = jwt.encode({"sub": "42"}, SECRET_KEY, algorithm=ALGORITHM)
        res_no_exp = self.client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token_no_exp}"})
        self.assertEqual(res_no_exp.status_code, 401)

        expired = jwt.encode(
            {"sub": "42", "exp": datetime.now(timezone.utc) - timedelta(minutes=5)},
            SECRET_KEY,
            algorithm=ALGORITHM,
        )
        res_exp = self.client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {expired}"})
        self.assertEqual(res_exp.status_code, 401)

    def test_cors_and_member1_guards(self):
        self.assertEqual(
            parse_cors_origins("*, https://amrit.vercel.app/ , http://localhost:3000"),
            ["https://amrit.vercel.app", "http://localhost:3000"],
        )
        self.assertIsNone(parse_cors_origin_regex(".*"))
        self.assertIsNotNone(
            parse_cors_origin_regex(r"^https://amrit-[a-z0-9-]+\.vercel\.app$")
        )

        with patch.dict(os.environ, {"MEMBER1_API_URL": ""}, clear=False):
            self.assertEqual(member1_client.ask_member1("hello"), {})
        with patch.dict(
            os.environ,
            {"MEMBER1_API_URL": "http://127.0.0.1:8002", "ENVIRONMENT": "production"},
            clear=False,
        ):
            self.assertIsNone(member1_client._resolve_member1_url())

    def test_end_to_end_api_workflows_and_ownership(self):
        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json(), {"status": "healthy"})

        # Unauthenticated access rejected
        self.assertEqual(self.client.get("/api/v1/users/me").status_code, 401)
        self.assertEqual(self.client.get("/api/v1/health/records").status_code, 401)
        self.assertEqual(self.client.get("/api/v1/vision/history").status_code, 401)

        # Short password rejected by backend validation
        weak_reg = self.client.post(
            "/api/v1/users/register",
            json={"name": "Weak", "email": "weak@example.com", "password": "123"},
        )
        self.assertEqual(weak_reg.status_code, 422)

        headers_a = self._register_and_login("Patient A", "patient.a@example.com", "Password123!")
        headers_b = self._register_and_login("Patient B", "patient.b@example.com", "Password123!")

        # Duplicate registration rejected
        dup = self.client.post(
            "/api/v1/users/register",
            json={"name": "Dup", "email": "patient.a@example.com", "password": "Password123!"},
        )
        self.assertEqual(dup.status_code, 400)

        # Profile GET & PUT
        me = self.client.get("/api/v1/users/me", headers=headers_a)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["email"], "patient.a@example.com")

        upd = self.client.put(
            "/api/v1/users/me",
            headers=headers_a,
            json={"age": 29, "gender": "Female", "location": "Mumbai"},
        )
        self.assertEqual(upd.status_code, 200)
        self.assertEqual(upd.json()["age"], 29)
        self.assertEqual(upd.json()["location"], "Mumbai")

        # Vaccinations: recommendations + optional next_due
        recs = self.client.get("/api/v1/vaccinations/recommendations")
        self.assertEqual(recs.status_code, 200)
        self.assertGreater(len(recs.json()), 0)

        v1 = self.client.post(
            "/api/v1/vaccinations/",
            headers=headers_a,
            json={"vaccine_name": "Tdap", "vaccination_date": "2026-01-15", "status": "Completed"},
        )
        self.assertEqual(v1.status_code, 200, v1.text)
        self.assertIsNone(v1.json()["next_due"])

        v2 = self.client.post(
            "/api/v1/vaccinations/",
            headers=headers_a,
            json={"vaccine_name": "Hepatitis B", "vaccination_date": "2026-02-01", "status": "Scheduled", "next_due": ""},
        )
        self.assertEqual(v2.status_code, 200, v2.text)
        self.assertIsNone(v2.json()["next_due"])

        # Health records + cross-user isolation
        hr = self.client.post(
            "/api/v1/health/records",
            headers=headers_a,
            json={"blood_group": None, "allergies": "", "conditions": "Seasonal Asthma", "notes": None},
        )
        self.assertEqual(hr.status_code, 200, hr.text)
        rec_id = hr.json()["id"]
        self.assertIsNone(hr.json()["blood_group"])
        self.assertIsNone(hr.json()["allergies"])

        # Patient B cannot see or delete Patient A's health record
        self.assertEqual(self.client.get("/api/v1/health/records", headers=headers_b).json(), [])
        del_b = self.client.delete(f"/api/v1/health/records/{rec_id}", headers=headers_b)
        self.assertEqual(del_b.status_code, 404)
        del_a = self.client.delete(f"/api/v1/health/records/{rec_id}", headers=headers_a)
        self.assertEqual(del_a.status_code, 200)

        # Chat + valid JSON chat history serialization
        with patch.dict(os.environ, {"GEMINI_API_KEY": "", "MEMBER1_API_URL": ""}, clear=False):
            chat = self.client.post(
                "/api/v1/chat/",
                headers=headers_a,
                json={"message": "I have fever and cough", "language": "en"},
            )
            self.assertEqual(chat.status_code, 200, chat.text)

        history = self.client.get("/api/v1/chat/history", headers=headers_a)
        self.assertEqual(history.status_code, 200, history.text)
        items = history.json()
        self.assertEqual(len(items), 1)
        parsed = json.loads(items[0]["response"])
        self.assertIn("answer", parsed)
        self.assertIn("summary", parsed["answer"])

        # Emergency endpoint
        em = self.client.post("/api/v1/emergency/", headers=headers_a, json={"message": "Chest pain"})
        self.assertEqual(em.status_code, 200, em.text)
        self.assertTrue(em.json()["emergency_detected"])

        # Public NLP analyze endpoint
        nlp_res = self.client.post("/api/chat/analyze", json={"raw_query": "chest pain", "language": "en"})
        self.assertEqual(nlp_res.status_code, 200)
        self.assertTrue(nlp_res.json()["is_emergency"])
        self.assertEqual(self.client.post("/api/chat/analyze", json={"raw_query": "   "}).status_code, 400)

        # Vision analyze + history (local heuristic fallback)
        buf = io.BytesIO()
        Image.new("RGB", (64, 64), color=(210, 120, 120)).save(buf, format="PNG")
        buf.seek(0)
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=False):
            vis = self.client.post(
                "/api/v1/vision/analyze",
                headers=headers_a,
                files={"image": ("rash.png", buf, "image/png")},
                data={"question": "Skin rash on arm", "language": "en"},
            )
        self.assertEqual(vis.status_code, 200, vis.text)
        self.assertIn("analysis", vis.json())
        self.assertTrue(vis.json()["filename"].endswith(".png"))

        # Reject invalid image content type
        bad_vis = self.client.post(
            "/api/v1/vision/analyze",
            headers=headers_a,
            files={"image": ("notes.txt", io.BytesIO(b"hello"), "text/plain")},
        )
        self.assertEqual(bad_vis.status_code, 400)

        vis_hist = self.client.get("/api/v1/vision/history", headers=headers_a)
        self.assertEqual(vis_hist.status_code, 200, vis_hist.text)
        self.assertEqual(vis_hist.json()["count"], 1)
        self.assertEqual(self.client.get("/api/v1/vision/history", headers=headers_b).json()["count"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
