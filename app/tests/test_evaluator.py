import pytest
from app.database.connection import SessionLocal, engine, Base
from app.models.models import Environment, Flag
from app.evaluator import evaluate_flag


@pytest.fixture(scope="module")
def db():
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture(scope="module", autouse=True)
def setup_test_data(db):
    # Clean slate: remove test data if it already exists, then create fresh
    env = db.query(Environment).filter(Environment.name == "test_env").first()
    if env:
        db.query(Environment).filter(Environment.id == env.id).delete()
        db.commit()

    for key in ["enabled_flag", "disabled_flag"]:
        existing = db.query(Flag).filter(Flag.key == key).first()
        if existing:
            db.delete(existing)
    db.commit()

    test_env = Environment(name="test_env")
    db.add(test_env)
    db.commit()
    db.refresh(test_env)

    enabled_flag = Flag(
        key="enabled_flag",
        type="boolean",
        default_value="false",
        enabled=True
    )
    disabled_flag = Flag(
        key="disabled_flag",
        type="boolean",
        default_value="false",
        enabled=False
    )
    db.add_all([enabled_flag, disabled_flag])
    db.commit()

    yield

    # Cleanup after tests run
    db.query(Environment).filter(Environment.id == test_env.id).delete()
    db.query(Flag).filter(Flag.key.in_(["enabled_flag", "disabled_flag"])).delete(synchronize_session=False)
    db.commit()


def test_enabled_flag_returns_true(db):
    result = evaluate_flag(db, "enabled_flag", "test_env")
    assert result["value"] is True
    assert result["reason"] == "flag_enabled_default"


def test_disabled_flag_returns_default(db):
    result = evaluate_flag(db, "disabled_flag", "test_env")
    assert result["value"] is False
    assert result["reason"] == "flag_disabled"


def test_flag_not_found(db):
    result = evaluate_flag(db, "nonexistent_flag", "test_env")
    assert result["value"] is False
    assert result["reason"] == "flag_not_found"


def test_environment_not_found(db):
    result = evaluate_flag(db, "enabled_flag", "nonexistent_env")
    assert result["value"] is False
    assert result["reason"] == "environment_not_found"


def test_empty_user_context(db):
    result = evaluate_flag(db, "enabled_flag", "test_env", user_context={})
    assert result["value"] is True