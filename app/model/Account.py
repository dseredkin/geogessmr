from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Role(Enum):
    ADMIN = 1
    USER = 2


@dataclass(frozen=True)
class Account:
    id: str
    name: str
    email: str
    role: Role
    creation_date: datetime
    hashed_password: str
