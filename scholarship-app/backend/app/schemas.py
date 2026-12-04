from typing import Optional
from pydantic import BaseModel, Field

class ApplicationCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    scholarship_type: str = Field(pattern="^(merit|need)$")
    cgpa: float = Field(ge=0.0, le=4.0)
    address: str = Field(min_length=5, max_length=300)
    phone: str = Field(pattern=r"^\+?[0-9]{10,15}$")

class ApplicationUpdate(BaseModel):
    address: Optional[str] = Field(default=None, min_length=5, max_length=300)
    phone: Optional[str] = Field(default=None, pattern=r"^\+?[0-9]{10,15}$")