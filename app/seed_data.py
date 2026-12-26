from app.database.connection import SessionLocal
from app.models.models import Environment, Flag, EnvironmentOverride

db = SessionLocal()

# Create an environment
dev_env = Environment(name="development", description="Developer environment")
db.add(dev_env)
db.commit()
db.refresh(dev_env)

# Create a boolean flag, enabled globally
flag1 = Flag(
    key="new_checkout_flow",
    type="boolean",
    default_value="false",
    enabled=True,
    description="New checkout UI",
    owner_team="payments"
)
db.add(flag1)

# Create a boolean flag, disabled globally
flag2 = Flag(
    key="dark_mode",
    type="boolean",
    default_value="false",
    enabled=False,
    description="Dark mode toggle",
    owner_team="frontend"
)
db.add(flag2)

db.commit()
db.refresh(flag1)
db.refresh(flag2)

# Example environment override: force dark_mode ON specifically in development
override1 = EnvironmentOverride(
    flag_id=flag2.id,
    environment_id=dev_env.id,
    value=True
)
db.add(override1)

db.commit()
db.close()

print("Seed data created successfully!")