"""Request and response models. Pydantic rejects bad input before it reaches business logic."""
import re
import unicodedata
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\+?[0-9]{10,15}$")


class StudentIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100, examples=["Neha Verma"])
    email: str = Field(max_length=254, examples=["neha.verma@example.com"])
    phone: str = Field(examples=["9876500010"])
    course: str = Field(min_length=1, examples=["BCA"])
    registration_date: date | None = Field(default=None, examples=["2026-12-01"])

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str) -> str:
        # L = letters, M = combining marks (needed for Indian and other scripts)
        if not all(unicodedata.category(c)[0] in "LM" or c in " .'-" for c in value):
            raise ValueError("Name may contain only letters, spaces, . ' and -")
        return " ".join(value.split())

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        if not EMAIL_RE.match(value):
            raise ValueError("Enter a valid email address")
        return value.lower()

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        value = re.sub(r"[ -]", "", value)
        if not PHONE_RE.match(value):
            raise ValueError("Phone must be 10 to 15 digits, optionally starting with +")
        return value

    @field_validator("registration_date")
    @classmethod
    def check_date(cls, value: date | None) -> date | None:
        if value and value > date.today():
            raise ValueError("Registration date cannot be in the future")
        return value


class Student(BaseModel):
    student_id: int
    name: str
    email: str
    phone: str
    course: str
    registration_date: date


class LoginIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=1, max_length=50, examples=["admin"])
    password: str = Field(min_length=1, max_length=128, examples=["admin123"])


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
