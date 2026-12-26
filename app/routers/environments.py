from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.models import Environment
from app.schemas.environment import EnvironmentCreate, EnvironmentUpdate, EnvironmentResponse

router = APIRouter(prefix="/environments", tags=["Environments"])


@router.post("", response_model=EnvironmentResponse)
def create_environment(env_data: EnvironmentCreate, db: Session = Depends(get_db)):
    existing = db.query(Environment).filter(Environment.name == env_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Environment with this name already exists")

    new_env = Environment(name=env_data.name, description=env_data.description)
    db.add(new_env)
    db.commit()
    db.refresh(new_env)
    return new_env


@router.get("", response_model=list[EnvironmentResponse])
def list_environments(db: Session = Depends(get_db)):
    return db.query(Environment).all()


@router.get("/{env_id}", response_model=EnvironmentResponse)
def get_environment(env_id: int, db: Session = Depends(get_db)):
    env = db.query(Environment).filter(Environment.id == env_id).first()
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found")
    return env


@router.put("/{env_id}", response_model=EnvironmentResponse)
def update_environment(env_id: int, env_data: EnvironmentUpdate, db: Session = Depends(get_db)):
    env = db.query(Environment).filter(Environment.id == env_id).first()
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found")

    if env_data.name is not None:
        env.name = env_data.name
    if env_data.description is not None:
        env.description = env_data.description

    db.commit()
    db.refresh(env)
    return env

@router.patch("/{env_id}", response_model=EnvironmentResponse)
def patch_environment(env_id: int, env_data: EnvironmentUpdate, db: Session = Depends(get_db)):
    env = db.query(Environment).filter(Environment.id == env_id).first()
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found")

    update_data = env_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(env, field, value)

    db.commit()
    db.refresh(env)
    return env

@router.delete("/{env_id}")
def delete_environment(env_id: int, db: Session = Depends(get_db)):
    env = db.query(Environment).filter(Environment.id == env_id).first()
    if not env:
        raise HTTPException(status_code=404, detail="Environment not found")

    db.delete(env)
    db.commit()
    return {"message": f"Environment {env_id} deleted successfully"}