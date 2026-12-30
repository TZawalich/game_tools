from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints

Username = Annotated[
        str, 
        StringConstraints(strip_whitespace=True, to_lower=True, min_length=3, max_length=50, pattern=r"^[^@]+$")
        ]

class UserRegister(BaseModel):
    email: Annotated[EmailStr, StringConstraints(to_lower=True)]
    username: Username
    password: Annotated[str, StringConstraints(min_length=8)]

class UserLogin(BaseModel):
    login: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True)]
    password: str

class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: Username
    email: Annotated[EmailStr, StringConstraints(to_lower=True)]
    created_at: datetime
    role: str

class PasswordReset(BaseModel):
    token: str
    new_password: Annotated[str, StringConstraints(min_length=8)]

class ForgotPassword(BaseModel):
    email: Annotated[EmailStr, StringConstraints(to_lower=True)]
