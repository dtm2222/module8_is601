
from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    model_validator
)

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    username: str
    password: str

class UserEmailLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRead(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CalculationType(str, Enum):
    Add = "Add"
    Sub = "Sub"
    Multiply = "Multiply"
    Divide = "Divide"


class CalculationCreate(BaseModel):
    a: float
    b: float
    type: CalculationType

    @model_validator(mode="after")
    def validate_calculation(self):
        if self.type == CalculationType.Divide and self.b == 0:
            raise ValueError("Cannot divide by zero")
        return self


class CalculationUpdate(CalculationCreate):
    pass


class CalculationRead(BaseModel):
    id: int
    a: float
    b: float
    type: CalculationType
    result: float
    user_id: int

    model_config = ConfigDict(from_attributes=True)

# Response schema for the calculation history dashboard
class CalculationReport(BaseModel):
    total_calculations: int
    average_result: float
    average_operand_a: float
    average_operand_b: float
    most_used_operation: str | None
    operation_counts: dict[str, int]