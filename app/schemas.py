from pydantic import BaseModel
from typing import Optional

# ─── Auth ───────────────────────────────────────────
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    is_admin: bool

    model_config = {"from_attributes": True}

# ─── Products ───────────────────────────────────────
class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    price: float
    image_url: Optional[str] = ""
    category: Optional[str] = ""
    stock: int = 0

class ProductOut(ProductCreate):
    id: int

    model_config = {"from_attributes": True}