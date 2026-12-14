from sqlalchemy.orm import Session

from app.models import User, Calculation
from app.schemas import UserCreate, CalculationCreate, CalculationUpdate
from app.security import hash_password
from app.calculation_factory import CalculationFactory

def create_user(db: Session, user: UserCreate) -> User:
    hashed_password = hash_password(user.password)

    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

def get_calculations(db: Session, user_id: int):
    return db.query(Calculation).filter(
        Calculation.user_id == user_id
    ).all()

def get_calculation(db: Session, calculation_id: int, user_id: int):
    return db.query(Calculation).filter(
        Calculation.id == calculation_id,
        Calculation.user_id == user_id
    ).first()


def create_calculation(
    db: Session,
    calculation: CalculationCreate,
    user_id: int
):
    result = CalculationFactory.calculate(
        calculation.a,
        calculation.b,
        calculation.type
    )

    new_calculation = Calculation(
        a=calculation.a,
        b=calculation.b,
        type=calculation.type.value,
        result=result,
        user_id=user_id
    )

    db.add(new_calculation)
    db.commit()
    db.refresh(new_calculation)

    return new_calculation


def update_calculation(
    db: Session,
    calculation_id: int,
    calculation: CalculationUpdate,
    user_id: int
):
    existing = get_calculation(db, calculation_id, user_id)

    if existing is None:
        return None

    existing.a = calculation.a
    existing.b = calculation.b
    existing.type = calculation.type.value
    existing.result = CalculationFactory.calculate(
        calculation.a,
        calculation.b,
        calculation.type
    )

    db.commit()
    db.refresh(existing)

    return existing


def delete_calculation(
    db: Session,
    calculation_id: int,
    user_id: int
):
    calculation = get_calculation(db, calculation_id, user_id)

    if calculation is None:
        return False

    db.delete(calculation)
    db.commit()

    return True


# Generate summary statistics from saved calculations
def summarize_calculations(calculations):
    total = len(calculations)

    operation_counts = {
        "Add": 0,
        "Sub": 0,
        "Multiply": 0,
        "Divide": 0
    }

    for calculation in calculations:
        operation_counts[calculation.type] += 1

    return {
        "total_calculations": total,
        "average_result": (
            round(sum(c.result for c in calculations) / total, 2)
            if total else 0
        ),
        "average_operand_a": (
            round(sum(c.a for c in calculations) / total, 2)
            if total else 0
        ),
        "average_operand_b": (
            round(sum(c.b for c in calculations) / total, 2)
            if total else 0
        ),
        "most_used_operation": (
            max(operation_counts, key=operation_counts.get)
            if total else None
        ),
        "operation_counts": operation_counts
    }


# Retrieve statistics for the authenticated user
def get_calculation_report(db: Session, user_id: int):
    calculations = get_calculations(db, user_id)
    return summarize_calculations(calculations)