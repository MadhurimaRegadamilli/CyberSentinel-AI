import re

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator

from backend.services import auth

router = APIRouter(prefix="/api/auth", tags=["auth"])
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Credentials(BaseModel):
    email: str = Field(max_length=254)
    password: str = Field(min_length=1, max_length=200)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not EMAIL.match(value):
            raise ValueError("Enter a valid email address.")
        return value


class Registration(Credentials):
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=8, max_length=200)


def _session(user: dict) -> dict:
    return {"token": auth.create_token(user), "user": user}


@router.post("/register", status_code=201)
def register(body: Registration) -> dict:
    return _session(auth.register_user(body.email, body.name.strip(), body.password))


@router.post("/login")
def login(body: Credentials) -> dict:
    return _session(auth.authenticate(body.email, body.password))


@router.get("/me")
def me(user: dict = Depends(auth.require_user)) -> dict:
    return {"user": user}