from sqlalchemy.orm import Session
from app.models.models import Flag, Environment, EnvironmentOverride


def evaluate_flag(db: Session, flag_key: str, environment_name: str, user_context: dict = None):
    """
    Evaluate a feature flag for a given environment and user context.

    Returns a dict: { "flag_key": ..., "value": ..., "reason": ... }
    """
    if user_context is None:
        user_context = {}

    # Step 1: Find the environment
    environment = db.query(Environment).filter(Environment.name == environment_name).first()
    if not environment:
        return {
            "flag_key": flag_key,
            "value": False,
            "reason": "environment_not_found"
        }

    # Step 2: Find the flag (flags are now global, not per-environment)
    flag = db.query(Flag).filter(Flag.key == flag_key).first()

    if not flag:
        return {
            "flag_key": flag_key,
            "value": False,
            "reason": "flag_not_found"
        }

    # Step 3: If the global flag is disabled, return default value immediately
    if not flag.enabled:
        return {
            "flag_key": flag_key,
            "value": _cast_value(flag.default_value, flag.type),
            "reason": "flag_disabled"
        }

    # Step 4: Check for an environment-specific override
    override = db.query(EnvironmentOverride).filter(
        EnvironmentOverride.flag_id == flag.id,
        EnvironmentOverride.environment_id == environment.id
    ).first()

    if override:
        return {
            "flag_key": flag_key,
            "value": override.value,
            "reason": "environment_override"
        }

    # Step 5: Flag is enabled globally and no override exists for this environment
    return {
        "flag_key": flag_key,
        "value": True if flag.type == "boolean" else _cast_value(flag.default_value, flag.type),
        "reason": "flag_enabled_default"
    }


def _cast_value(value: str, value_type: str):
    """Convert the stored string value into the correct Python type."""
    if value_type == "boolean":
        return value.lower() == "true"
    if value_type == "number":
        try:
            return float(value)
        except (ValueError, TypeError):
            return 0
    return value  # string