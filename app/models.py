from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base


class Environment(Base):
    __tablename__ = "environments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)  # Dev / UAT / Prod
    description = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    overrides = relationship("EnvironmentOverride", back_populates="environment")


class Flag(Base):
    __tablename__ = "flags"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, index=True, nullable=False, unique=True)  # unique flag name
    description = Column(String, nullable=True)                    # what feature it controls
    type = Column(String, nullable=False, default="boolean")       # boolean, string, number
    default_value = Column(String, nullable=False, default="false")
    enabled = Column(Boolean, default=False)                       # global ON/OFF switch
    owner_team = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    targeting_rules = relationship("TargetingRule", back_populates="flag")
    overrides = relationship("EnvironmentOverride", back_populates="flag")


class EnvironmentOverride(Base):
    __tablename__ = "environment_overrides"

    id = Column(Integer, primary_key=True, index=True)
    flag_id = Column(Integer, ForeignKey("flags.id"), index=True)
    environment_id = Column(Integer, ForeignKey("environments.id"), index=True)
    value = Column(Boolean, nullable=False)  # true = enabled in this environment

    flag = relationship("Flag", back_populates="overrides")
    environment = relationship("Environment", back_populates="overrides")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String, nullable=False)          # e.g. "create", "update", "delete"
    performed_by = Column(String, nullable=False)     # who did it
    new_value = Column(JSON, nullable=True)
    old_value = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class TargetingRule(Base):
    __tablename__ = "targeting_rules"

    id = Column(Integer, primary_key=True, index=True)
    flag_id = Column(Integer, ForeignKey("flags.id"))
    rule_type = Column(String, nullable=False)   # "user", "group", "percentage"
    rule_value = Column(String, nullable=False)
    priority = Column(Integer, default=0)

    flag = relationship("Flag", back_populates="targeting_rules")


class FlagVersion(Base):
    __tablename__ = "flag_versions"

    id = Column(Integer, primary_key=True, index=True)
    flag_id = Column(Integer, ForeignKey("flags.id"))
    version_number = Column(Integer, nullable=False)
    snapshot = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    flag = relationship("Flag")


class UserGroupMembership(Base):
    __tablename__ = "user_group_memberships"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, nullable=False, index=True)
    group_name = Column(String, nullable=False)