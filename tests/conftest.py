import os
import subprocess
import time
import pytest
import requests
import sys

from playwright.sync_api import sync_playwright


@pytest.fixture(scope="session")
def fastapi_server():
    """
    Start a dedicated FastAPI server for E2E testing.
    """
    test_database_url = os.environ["TEST_DATABASE_URL"]

    if not test_database_url.endswith("/fastapi_test_db"):
        raise RuntimeError("Tests must use fastapi_test_db")

    env = os.environ.copy()
    env["DATABASE_URL"] = test_database_url

    server_url = "http://127.0.0.1:8001"

    fastapi_process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8001"
        ],
        env=env
    )

    try:
        print("Starting FastAPI test server...")

        start_time = time.time()

        while time.time() - start_time < 30:
            if fastapi_process.poll() is not None:
                raise RuntimeError("FastAPI test server exited.")

            try:
                response = requests.get(
                    f"{server_url}/docs",
                    timeout=2
                )

                if response.status_code == 200:
                    break

            except requests.exceptions.RequestException:
                pass

            time.sleep(1)

        else:
            raise RuntimeError("FastAPI test server failed to start.")

        yield server_url

    finally:
        fastapi_process.terminate()
        fastapi_process.wait()


@pytest.fixture(scope="session")
def playwright_instance_fixture():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance_fixture):
    browser = playwright_instance_fixture.chromium.launch(
        headless=True
    )

    yield browser
    browser.close()


@pytest.fixture(scope="function")
def page(browser):
    page = browser.new_page()

    yield page
    page.close()
