import os
import pytest

from uuid import uuid4
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from main import app
from app.database import Base, get_db
from app.models import Calculation, User
from app.security import hash_password
from app.schemas import CalculationCreate, CalculationRead
from app.calculation_factory import CalculationFactory


TEST_DATABASE_URL = os.environ["TEST_DATABASE_URL"]

if not TEST_DATABASE_URL.endswith("/fastapi_test_db"):
    raise RuntimeError("Tests must use fastapi_test_db")

engine = create_engine(TEST_DATABASE_URL)
TestingSession = sessionmaker(bind=engine)


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSession()

    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def test_user(db):
    unique_id = uuid4().hex[:8]

    user = User(
        username=f"testuser_{unique_id}",
        email=f"test_{unique_id}@example.com",
        password_hash=hash_password("TestPassword123!")
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    try:
        yield user
    finally:
        db.rollback()
        db.delete(user)
        db.commit()


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def auth_client(client, test_user):
    response = client.post("/login", json={
        "email": test_user.email,
        "password": "TestPassword123!"
    })

    assert response.status_code == 200

    token = response.json()["access_token"]

    client.headers.update({
        "Authorization": f"Bearer {token}"
    })

    return client


def test_save_calculation(db, test_user):
    data = CalculationCreate(a=10, b=5, type="Add")

    result = CalculationFactory.calculate(
        data.a, data.b, data.type
    )

    calculation = Calculation(
        a=data.a,
        b=data.b,
        type=data.type.value,
        result=result,
        user_id=test_user.id
    )

    db.add(calculation)
    db.commit()
    db.refresh(calculation)

    try:
        assert calculation.id is not None
        assert calculation.result == 15

        saved = db.execute(
            select(Calculation).where(
                Calculation.id == calculation.id
            )
        ).scalar_one()

        assert saved.a == 10
        assert saved.b == 5
        assert saved.type == "Add"
        assert saved.result == 15
        assert saved.user_id == test_user.id

        output = CalculationRead.model_validate(saved)
        assert output.id == calculation.id
        assert output.result == 15
    finally:
        db.delete(calculation)
        db.commit()


def test_invalid_calculation_type():
    with pytest.raises(ValidationError):
        CalculationCreate(
            a=10,
            b=5,
            type="Invalid"
        )


def test_division_by_zero():
    with pytest.raises(ValidationError):
        CalculationCreate(
            a=10,
            b=0,
            type="Divide"
        )


def test_save_division(db, test_user):
    data = CalculationCreate(a=20, b=4, type="Divide")

    result = CalculationFactory.calculate(
        data.a, data.b, data.type
    )

    calculation = Calculation(
        a=data.a,
        b=data.b,
        type=data.type.value,
        result=result,
        user_id=test_user.id
    )

    db.add(calculation)
    db.commit()
    db.refresh(calculation)

    try:
        assert calculation.id is not None
        assert calculation.result == 5

        saved = db.get(Calculation, calculation.id)

        assert saved is not None
        assert saved.type == "Divide"
        assert saved.result == 5
        assert saved.user_id == test_user.id
    finally:
        db.delete(calculation)
        db.commit()


def test_calculation_bread(auth_client, db, test_user):
    # Add
    response = auth_client.post("/calculations", json={
        "a": 10,
        "b": 5,
        "type": "Add"
    })

    assert response.status_code == 201
    calculation_id = response.json()["id"]

    try:
        assert response.json()["result"] == 15
        assert response.json()["user_id"] == test_user.id

        # Browse
        response = auth_client.get("/calculations")
        assert response.status_code == 200
        assert any(
            item["id"] == calculation_id
            for item in response.json()
        )

        # Read
        response = auth_client.get(
            f"/calculations/{calculation_id}"
        )
        assert response.status_code == 200
        assert response.json()["result"] == 15

        # Edit
        response = auth_client.put(
            f"/calculations/{calculation_id}",
            json={
                "a": 20,
                "b": 5,
                "type": "Multiply"
            }
        )

        assert response.status_code == 200
        assert response.json()["result"] == 100

        # Verify database update
        db.expire_all()
        saved = db.get(Calculation, calculation_id)
        assert saved.result == 100
        assert saved.type == "Multiply"

        # Delete
        response = auth_client.delete(
            f"/calculations/{calculation_id}"
        )
        assert response.status_code == 204

        # Verify deletion
        response = auth_client.get(
            f"/calculations/{calculation_id}"
        )
        assert response.status_code == 404

    finally:
        db.rollback()
        remaining = db.get(Calculation, calculation_id)

        if remaining is not None:
            db.delete(remaining)
            db.commit()


def test_api_invalid_calculation_type(auth_client):
    response = auth_client.post("/calculations", json={
        "a": 10,
        "b": 5,
        "type": "Invalid"
    })

    assert response.status_code == 400
    assert "error" in response.json()


def test_api_division_by_zero(auth_client):
    response = auth_client.post("/calculations", json={
        "a": 10,
        "b": 0,
        "type": "Divide"
    })

    assert response.status_code == 400
    assert "error" in response.json()


def test_api_calculation_not_found(auth_client):
    response = auth_client.get("/calculations/-1")

    assert response.status_code == 404
    assert response.json()["error"] == "Calculation not found"


def test_unauthorized_access(client):
    payload = {"a": 10, "b": 5, "type": "Add"}

    assert client.get("/calculations").status_code == 401
    assert client.get("/calculations/1").status_code == 401
    assert client.post("/calculations", json=payload).status_code == 401
    assert client.put("/calculations/1", json=payload).status_code == 401
    assert client.delete("/calculations/1").status_code == 401


def test_calculation_ownership(auth_client, db):
    unique_id = uuid4().hex[:8]

    other_user = User(
        username=f"other_{unique_id}",
        email=f"other_{unique_id}@example.com",
        password_hash=hash_password("TestPassword123!")
    )

    db.add(other_user)
    db.commit()
    db.refresh(other_user)

    try:
        calculation = Calculation(
            a=10,
            b=5,
            type="Add",
            result=15,
            user_id=other_user.id
        )

        db.add(calculation)
        db.commit()
        db.refresh(calculation)

        calculation_id = calculation.id

        # Another user's calculation must not appear
        response = auth_client.get("/calculations")
        assert response.status_code == 200
        assert all(
            item["id"] != calculation_id
            for item in response.json()
        )

        # Cannot read another user's calculation
        response = auth_client.get(
            f"/calculations/{calculation_id}"
        )
        assert response.status_code == 404

        # Cannot edit another user's calculation
        response = auth_client.put(
            f"/calculations/{calculation_id}",
            json={"a": 20, "b": 5, "type": "Multiply"}
        )
        assert response.status_code == 404

        # Cannot delete another user's calculation
        response = auth_client.delete(
            f"/calculations/{calculation_id}"
        )
        assert response.status_code == 404

        db.expire_all()
        saved = db.get(Calculation, calculation_id)
        assert saved is not None
        assert saved.result == 15

    finally:
        db.rollback()
        db.delete(other_user)
        db.commit()


def test_calculation_report(auth_client):
    calculation_ids = []

    try:
        for payload in [
            {"a": 10, "b": 5, "type": "Add"},
            {"a": 20, "b": 5, "type": "Multiply"},
            {"a": 8, "b": 2, "type": "Add"}
        ]:
            response = auth_client.post("/calculations", json=payload)
            assert response.status_code == 201
            calculation_ids.append(response.json()["id"])

        response = auth_client.get("/reports/calculations")
        assert response.status_code == 200

        report = response.json()

        assert report["total_calculations"] == 3
        assert report["average_result"] == 41.67
        assert report["average_operand_a"] == 12.67
        assert report["average_operand_b"] == 4.0
        assert report["most_used_operation"] == "Add"
        assert report["operation_counts"]["Add"] == 2
        assert report["operation_counts"]["Multiply"] == 1

    finally:
        for calculation_id in calculation_ids:
            auth_client.delete(f"/calculations/{calculation_id}")


def test_report_empty_history(auth_client):
    response = auth_client.get("/reports/calculations")
    assert response.status_code == 200

    report = response.json()

    assert report["total_calculations"] == 0
    assert report["average_result"] == 0
    assert report["most_used_operation"] is None
    assert sum(report["operation_counts"].values()) == 0


def test_report_unauthorized(client):
    response = client.get("/reports/calculations")
    assert response.status_code == 401


def test_report_user_isolation(auth_client, db):
    unique_id = uuid4().hex[:8]

    other_user = User(
        username=f"report_{unique_id}",
        email=f"report_{unique_id}@example.com",
        password_hash=hash_password("TestPassword123!")
    )

    db.add(other_user)
    db.commit()
    db.refresh(other_user)

    try:
        calculation = Calculation(
            a=100,
            b=100,
            type="Add",
            result=200,
            user_id=other_user.id
        )

        db.add(calculation)
        db.commit()

        response = auth_client.get("/reports/calculations")

        assert response.status_code == 200
        assert response.json()["total_calculations"] == 0

    finally:
        db.rollback()
        db.query(Calculation).filter(
            Calculation.user_id == other_user.id
        ).delete()
        db.delete(other_user)
        db.commit()
