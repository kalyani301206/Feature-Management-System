from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.models import Flag
from app.schemas.flag import FlagCreate, FlagUpdate, FlagResponse


router = APIRouter(
    prefix="/flags",
    tags=["Feature Flags"]
)


# 1. Create Flag
@router.post("", response_model=FlagResponse)
def create_flag(
    flag_data: FlagCreate,
    db: Session = Depends(get_db)
):
    existing = db.query(Flag).filter(
        Flag.key == flag_data.key
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Feature flag with this key already exists"
        )

    new_flag = Flag(
        key=flag_data.key,
        description=flag_data.description,
        type=flag_data.type,
        default_value=flag_data.default_value,
        enabled=flag_data.enabled,
        owner_team=flag_data.owner_team
    )

    db.add(new_flag)
    db.commit()
    db.refresh(new_flag)

    return new_flag


# 2. List Flags
@router.get("", response_model=list[FlagResponse])
def list_flags(
    db: Session = Depends(get_db)
):
    return db.query(Flag).all()


# 3. Get Single Flag
@router.get("/{flag_id}", response_model=FlagResponse)
def get_flag(
    flag_id: int,
    db: Session = Depends(get_db)
):
    flag = db.query(Flag).filter(
        Flag.id == flag_id
    ).first()

    if not flag:
        raise HTTPException(
            status_code=404,
            detail="Feature flag not found"
        )

    return flag


# 4. Update Flag
@router.put("/{flag_id}", response_model=FlagResponse)
def update_flag(
    flag_id: int,
    flag_data: FlagUpdate,
    db: Session = Depends(get_db)
):
    flag = db.query(Flag).filter(
        Flag.id == flag_id
    ).first()

    if not flag:
        raise HTTPException(
            status_code=404,
            detail="Feature flag not found"
        )

    if flag_data.key is not None:
        existing = db.query(Flag).filter(
            Flag.key == flag_data.key,
            Flag.id != flag_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Feature flag with this key already exists"
            )

        flag.key = flag_data.key

    if flag_data.description is not None:
        flag.description = flag_data.description

    if flag_data.type is not None:
        flag.type = flag_data.type

    if flag_data.default_value is not None:
        flag.default_value = flag_data.default_value

    if flag_data.enabled is not None:
        flag.enabled = flag_data.enabled

    if flag_data.owner_team is not None:
        flag.owner_team = flag_data.owner_team

    db.commit()
    db.refresh(flag)

    return flag

# 4b. Patch Flag (partial update)
@router.patch("/{flag_id}", response_model=FlagResponse)
def patch_flag(
    flag_id: int,
    flag_data: FlagUpdate,
    db: Session = Depends(get_db)
):
    flag = db.query(Flag).filter(
        Flag.id == flag_id
    ).first()

    if not flag:
        raise HTTPException(
            status_code=404,
            detail="Feature flag not found"
        )

    update_data = flag_data.model_dump(exclude_unset=True)

    if "key" in update_data:
        existing = db.query(Flag).filter(
            Flag.key == update_data["key"],
            Flag.id != flag_id
        ).first()

        if existing:
            raise HTTPException(
                status_code=400,
                detail="Feature flag with this key already exists"
            )

    for field, value in update_data.items():
        setattr(flag, field, value)

    db.commit()
    db.refresh(flag)

    return flag

# 5. Delete Flag
@router.delete("/{flag_id}")
def delete_flag(
    flag_id: int,
    db: Session = Depends(get_db)
):
    flag = db.query(Flag).filter(
        Flag.id == flag_id
    ).first()

    if not flag:
        raise HTTPException(
            status_code=404,
            detail="Feature flag not found"
        )

    db.delete(flag)
    db.commit()

    return {
        "message": f"Feature flag {flag_id} deleted successfully"
    }