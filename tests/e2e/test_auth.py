from uuid import uuid4
from playwright.sync_api import expect



# Test 1: Successful registration
def test_successful_registration(fastapi_server, page):
    unique_id = uuid4().hex[:8]

    page.goto(f"{fastapi_server}/register")

    page.fill("#username", f"test_{unique_id}")
    page.fill("#email", f"test_{unique_id}@example.com")
    page.fill("#password", "TestPassword123")
    page.fill("#confirm-password", "TestPassword123")

    page.get_by_role("button", name="Register").click()

    expect(page.locator("#message")).to_have_text(
        "Registration successful!"
    )


# Test 2: Successful login
def test_successful_login(fastapi_server, page):
    unique_id = uuid4().hex[:8]
    email = f"login_{unique_id}@example.com"
    password = "TestPassword123"

    response = page.request.post(
        f"{fastapi_server}/register",
        data={
            "username": f"login_{unique_id}",
            "email": email,
            "password": password
        }
    )
    assert response.status == 201

    page.goto(f"{fastapi_server}/login")
    page.fill("#email", email)
    page.fill("#password", password)
    page.get_by_role("button", name="Login").click()

    expect(page.locator("#message")).to_have_text(
        "Login successful!"
    )

    assert page.evaluate(
        "localStorage.getItem('access_token')"
    ) is not None


# Test 3: Short password validation
def test_short_password(fastapi_server, page):
    page.goto(f"{fastapi_server}/register")

    page.fill("#username", "shortpassword")
    page.fill("#email", "shortpassword@example.com")
    page.fill("#password", "123")
    page.fill("#confirm-password", "123")

    page.get_by_role("button", name="Register").click()

    expect(page.locator("#message")).to_have_text(
        "Password must be at least 8 characters."
    )


# Test 4: Incorrect login credentials
def test_invalid_login(fastapi_server, page):
    unique_id = uuid4().hex[:8]
    email = f"invalid_{unique_id}@example.com"

    response = page.request.post(
        f"{fastapi_server}/register",
        data={
            "username": f"invalid_{unique_id}",
            "email": email,
            "password": "TestPassword123"
        }
    )
    assert response.status == 201

    page.goto(f"{fastapi_server}/login")

    page.fill("#email", email)
    page.fill("#password", "WrongPassword123")

    with page.expect_response(
        lambda response: response.url.endswith("/login")
        and response.request.method == "POST"
    ) as response_info:
        page.get_by_role("button", name="Login").click()

    assert response_info.value.status == 401

    expect(page.locator("#message")).to_have_text(
        "Invalid email or password"
    )

    assert page.evaluate(
        "localStorage.getItem('access_token')"
    ) is None
