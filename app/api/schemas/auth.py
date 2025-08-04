from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class SignUpRequest(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(...)
    name: str = Field(...)


class SignInRequest(BaseModel):
    email: EmailStr = Field(...)
    password: str = Field(...)


class AuthTokenResponse(BaseModel):
    token: str = Field(...)
    expires_at: datetime = Field(...)


class UserResponse(BaseModel):
    id: int = Field(...)
    email: str = Field(...)
    name: str = Field(...)
    role: str = Field(...)
    creation_date: str = Field(...)


class SignUpResponse(BaseModel):
    message: str = Field(default="User successfully registered")
