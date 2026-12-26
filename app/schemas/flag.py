from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FlagCreate(BaseModel):
    key: str
    description: Optional[str] = None
    type: str = "boolean"
    default_value: str = "false"
    enabled: bool = False
    owner_team: Optional[str] = None


class FlagUpdate(BaseModel):
    key: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    default_value: Optional[str] = None
    enabled: Optional[bool] = None
    owner_team: Optional[str] = None


class FlagResponse(BaseModel):
    id: int
    key: str
    description: Optional[str] = None
    type: str
    default_value: str
    enabled: Optional[bool] = None
    owner_team: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True