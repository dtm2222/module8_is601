import pytest
from uuid import uuid4
from playwright.sync_api import expect


@pytest.fixture
def authenticated_page(page, fastapi_server):
    """Register and log in a unique test user."""
    unique_id = uuid4().hex[:8]
    email = f"e2e_{unique_id}@example.com"
    password = "TestPassword123!"

    response = page.request.post(
        f"{fastapi_server}/register",
        data={
            "username": f"e2e_{unique_id}",
            "email": email,
            "password": password
        }
    )

    assert response.status in (200, 201)

    page.goto(f"{fastapi_server}/login")
    page.fill("#email", email)
    page.fill("#password", password)
    page.click("#login-form button[type='submit']")

    expect(page.locator("#calculation-form")).to_be_visible(
        timeout=10000
    )

    return page


@pytest.mark.e2e
def test_authenticated_dashboard(authenticated_page):
    """Verify that a logged-in user can access the dashboard."""
    page = authenticated_page

    expect(page.locator("#calculation-form")).to_be_visible()
    expect(page.locator("#logout-button")).to_be_visible()


@pytest.mark.e2e
def test_calculator_bread(authenticated_page):
    """Test Add, Browse, Read, Edit and Delete."""
    page = authenticated_page

    # Add
    page.fill("#a", "10")
    page.fill("#b", "5")
    page.select_option("#type", "Add")
    page.click("#save-button")

    expect(page.locator("#result")).to_have_text(
        "Calculation Result: 15"
    )

    # Browse
    row = page.locator("#calculation-history tr").filter(
        has_text="Add"
    )

    expect(row).to_have_count(1)
    expect(row).to_contain_text("15")

    calculation_id = row.locator("td").first.inner_text()

    # Read
    row.get_by_role("button", name="View", exact=True).click()

    expect(page.locator("#result")).to_contain_text(
        f"Calculation {calculation_id}"
    )

    # Edit
    row.get_by_role("button", name="Edit", exact=True).click()

    expect(page.locator("#a")).to_have_value("10")

    page.fill("#a", "20")
    page.fill("#b", "5")
    page.select_option("#type", "Multiply")
    page.click("#save-button")

    expect(page.locator("#result")).to_have_text(
        "Calculation Result: 100"
    )

    updated_row = page.locator(
        "#calculation-history tr"
    ).filter(has_text="Multiply")

    expect(updated_row).to_contain_text("100")

    # Delete
    page.once("dialog", lambda dialog: dialog.accept())

    updated_row.get_by_role(
        "button", name="Delete", exact=True
    ).click()

    expect(page.locator("#result")).to_have_text(
        "Calculation deleted successfully!"
    )

    expect(updated_row).to_have_count(0)


@pytest.mark.e2e
def test_calculator_divide_by_zero(authenticated_page):
    """Verify client-side validation."""
    page = authenticated_page

    page.fill("#a", "10")
    page.fill("#b", "0")
    page.select_option("#type", "Divide")
    page.click("#save-button")

    expect(page.locator("#message")).to_contain_text(
        "Cannot divide by zero."
    )


@pytest.mark.e2e
def test_unauthorized_access(page, fastapi_server):
    """Verify that unauthenticated users cannot access calculations."""
    page.goto(fastapi_server)

    expect(page).to_have_url(
        f"{fastapi_server}/login"
    )

    response = page.request.get(
        f"{fastapi_server}/calculations"
    )

    assert response.status == 401


@pytest.mark.e2e
def test_logout(authenticated_page, fastapi_server):
    """Verify that logout removes the authentication token."""
    page = authenticated_page

    page.click("#logout-button")

    expect(page).to_have_url(
        f"{fastapi_server}/login"
    )

    assert page.evaluate(
        "localStorage.getItem('access_token')"
    ) is None


@pytest.mark.e2e
def test_report_dashboard(authenticated_page):
    """Verify that dashboard statistics update automatically."""
    page = authenticated_page

    # Verify empty report
    expect(page.locator("#calculation-report")).to_be_visible()
    expect(page.locator("#total-calculations")).to_have_text("0")
    expect(page.locator("#average-result")).to_have_text("0.00")

    # Add a calculation
    page.fill("#a", "10")
    page.fill("#b", "5")
    page.select_option("#type", "Add")
    page.click("#save-button")

    # Verify updated statistics
    expect(page.locator("#total-calculations")).to_have_text("1")
    expect(page.locator("#average-result")).to_have_text("15.00")
    expect(page.locator("#most-used-operation")).to_have_text("Addition")

    # Add another calculation
    page.fill("#a", "20")
    page.fill("#b", "5")
    page.select_option("#type", "Multiply")
    page.click("#save-button")

    expect(page.locator("#total-calculations")).to_have_text("2")
    expect(page.locator("#average-result")).to_have_text("57.50")
    expect(page.locator("#average-operand-a")).to_have_text("15.00")
    expect(page.locator("#average-operand-b")).to_have_text("5.00")

    # Delete the multiplication calculation
    row = page.locator("#calculation-history tr").filter(
        has_text="Multiply"
    )

    page.once("dialog", lambda dialog: dialog.accept())
    row.get_by_role("button", name="Delete", exact=True).click()

    expect(page.locator("#total-calculations")).to_have_text("1")
    expect(page.locator("#average-result")).to_have_text("15.00")


@pytest.mark.e2e
def test_report_invalid_calculation(authenticated_page):
    """Verify invalid calculations do not affect statistics."""
    page = authenticated_page

    expect(page.locator("#average-result")).to_have_text("0.00")

    page.fill("#a", "10")
    page.fill("#b", "0")
    page.select_option("#type", "Divide")
    page.click("#save-button")

    expect(page.locator("#message")).to_contain_text(
        "Cannot divide by zero."
    )

    expect(page.locator("#total-calculations")).to_have_text("0")
    expect(page.locator("#average-result")).to_have_text("0.00")
