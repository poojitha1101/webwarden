"""Tests for all 5 WebWarden labs, simulators, patch verification, dashboard, and CTF targets."""

from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import get_db
from app.main import app
from app.models import Base


@pytest.fixture()
def client(tmp_path: Path) -> Generator[TestClient, None, None]:
    """Provide a TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_webwarden.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def _override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def test_dashboard_and_labs_catalog_seed(client: TestClient) -> None:
    dash = client.get("/api/v1/dashboard")
    assert dash.status_code == 200
    body = dash.json()
    assert body["agent"]["callsign"] == "AGENT_K09"
    assert body["agent"]["level"] == 7
    assert len(body["capabilities"]) == 5

    catalog = client.get("/api/v1/labs")
    assert catalog.status_code == 200
    labs = catalog.json()["labs"]
    assert len(labs) == 5
    by_slug = {lab["slug"]: lab for lab in labs}
    assert by_slug["sql-injection"]["status"] == "in_progress"
    assert by_slug["network-packet-inspection"]["status"] == "locked"


def test_each_lab_has_unique_curriculum_and_simulator(client: TestClient) -> None:
    # Check all 4 initially unlocked labs have distinct sandbox_kind and content
    expected_kinds = {
        "sql-injection": "sqli",
        "phishing-analysis": "phishing",
        "password-hash-cracking": "hash_cracking",
        "cryptography-ciphers": "crypto_ciphers",
    }
    for slug, expected_kind in expected_kinds.items():
        res = client.get(f"/api/v1/labs/{slug}")
        assert res.status_code == 200
        detail = res.json()
        assert detail["slug"] == slug
        assert detail["breach_section"]["sandbox_kind"] == expected_kind
        assert len(detail["vector_section"]["anatomy_cards"]) == 3
        assert len(detail["patch_section"]["verification_options"]) == 3


def test_sqli_simulation_and_patch_verify_unlocks_lab04(client: TestClient) -> None:
    # Run SQLi exploit simulation
    sim = client.post(
        "/api/v1/labs/sql-injection/simulate",
        json={"payload": {"username": "admin' OR '1'='1' --", "password": "x"}},
    )
    assert sim.status_code == 200
    assert sim.json()["exploited"] is True
    assert sim.json()["preview"]["comment_nullified"] is True

    # Wrong patch option should be rejected
    bad_verify = client.post(
        "/api/v1/labs/sql-injection/verify",
        json={"selected_option_id": "blacklist"},
    )
    assert bad_verify.status_code == 200
    assert bad_verify.json()["verified"] is False

    # Correct patch awards 350 XP, still below 5000 (3700 + 350 = 4050)
    good_verify = client.post(
        "/api/v1/labs/sql-injection/verify",
        json={"selected_option_id": "parameterized"},
    )
    assert good_verify.status_code == 200
    assert good_verify.json()["verified"] is True
    assert good_verify.json()["xp_awarded"] == 350

    # Complete crypto lab (+650 XP) and password lab (+500 XP) -> levels up to 8 & unlocks LAB_04!
    client.post(
        "/api/v1/labs/cryptography-ciphers/verify",
        json={"selected_option_id": "aead_csprng_nonce"},
    )
    up = client.post(
        "/api/v1/labs/password-hash-cracking/verify",
        json={"selected_option_id": "argon2id_salt"},
    )
    assert up.status_code == 200
    assert up.json()["agent"]["level"] == 8

    net_detail = client.get("/api/v1/labs/network-packet-inspection")
    assert net_detail.status_code == 200
    assert net_detail.json()["breach_section"]["sandbox_kind"] == "packet_inspection"

    net_sim = client.post(
        "/api/v1/labs/network-packet-inspection/simulate",
        json={"payload": {"bpf_filter": "http.request", "inspect_frame": "104"}},
    )
    assert net_sim.status_code == 200
    assert net_sim.json()["exploited"] is True
    assert len(net_sim.json()["preview"]["frames"]) == 1


def test_phishing_hash_and_crypto_simulators(client: TestClient) -> None:
    phish = client.post(
        "/api/v1/labs/phishing-analysis/simulate",
        json={
            "payload": {
                "from_header": "Security <alert@paypal.com>",
                "return_path": "ops@pаypаl.com",
                "spf_result": "fail",
                "dkim_result": "fail",
                "link_url": "https://xn--pypl-7qa.example/login",
            }
        },
    )
    assert phish.status_code == 200
    assert phish.json()["exploited"] is True
    assert phish.json()["preview"]["risk_score"] >= 75

    cracked = client.post(
        "/api/v1/labs/password-hash-cracking/simulate",
        json={
            "payload": {
                "algorithm": "md5",
                "target_hash": "5f4dcc3b5aa765d61d8327deb882cf99",
                "candidate_password": "password",
            }
        },
    )
    assert cracked.status_code == 200
    assert cracked.json()["preview"]["matched"] is True

    crypto = client.post(
        "/api/v1/labs/cryptography-ciphers/simulate",
        json={
            "payload": {
                "mode": "AES-GCM-REUSED-NONCE",
                "plaintext_a": "HELLO_ALICE",
                "plaintext_b": "HELLO_MALLO",
                "nonce_hex": "00112233",
            }
        },
    )
    assert crypto.status_code == 200
    assert crypto.json()["exploited"] is True


def test_targets_flag_submission(client: TestClient) -> None:
    res = client.post(
        "/api/v1/targets/submit-flag",
        json={"flag": "flag{jwt_alg_none_bypass}"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["verified"] is True
    assert body["xp_awarded"] == 300

    # Resubmission should not double award
    res_dup = client.post(
        "/api/v1/targets/submit-flag",
        json={"flag": "flag{jwt_alg_none_bypass}"},
    )
    assert res_dup.status_code == 200
    assert res_dup.json()["already_solved"] is True
    assert res_dup.json()["xp_awarded"] == 0
