from app.database.connection import SessionLocal
from app.evaluator import evaluate_flag

db = SessionLocal()

print(evaluate_flag(db, "new_checkout_flow", "development"))
print(evaluate_flag(db, "dark_mode", "development"))
print(evaluate_flag(db, "does_not_exist", "development"))
print(evaluate_flag(db, "new_checkout_flow", "production"))

db.close()