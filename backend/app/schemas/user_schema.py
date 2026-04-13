from pydantic import BaseModel
from typing import Optional
from app.models.enums import UserRole, AgentRole

class UserLoginSchema(BaseModel):
    email: str
    password: str

class TokenSchema(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    role: UserRole

class UserBase(BaseModel):
    name: str
    email: str
    phone: str

class UserCreate(UserBase):
    password: str

# Role-specific creations
class CustomerCreate(UserCreate):
    address: Optional[str] = None
    city: Optional[str] = None

class AdminCreate(UserCreate):
    department: Optional[str] = None

class AgentCreate(UserCreate):
    agent_role: AgentRole
    bike_license_no: Optional[str] = None
    max_load_small: Optional[float] = None
    truck_license_no: Optional[str] = None
    heavy_capacity: Optional[float] = None

class UserResponse(UserBase):
    user_id: int
    role: UserRole
    
    class Config:
        from_attributes = True
