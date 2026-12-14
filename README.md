# FastAPI Calculator - PostgreSQL, JWT Authentication & BREAD Operations

## Project Overview

This project is a web-based calculator built using Python and FastAPI. Throughout the previous modules, I expanded the application by adding database functionality, user management, JWT authentication, automated testing, Docker, and a CI/CD pipeline.

In this module, I implemented authenticated BREAD operations that allow users to browse, read, edit, add, and delete their own calculations. I also updated the front-end interface to allow users to manage their calculation history directly from the calculator dashboard.

## Features

- Addition, subtraction, multiplication, and division
- PostgreSQL database integration
- SQLAlchemy models and database operations
- Pydantic input validation
- Argon2 password hashing
- JWT authentication and authorization
- User registration, login, and logout
- User-specific calculation history
- Authenticated BREAD operations
- Interactive calculator dashboard
- Client-side form validation
- Automated unit, integration, and Playwright testing
- Docker containerization
- GitHub Actions CI/CD pipeline
- Trivy security scanning
- Automated deployment to Docker Hub

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Web application and API framework |
| PostgreSQL | Relational database |
| SQLAlchemy | Database models and interactions |
| Pydantic | Data validation |
| Argon2 | Password hashing |
| PyJWT | JWT authentication |
| HTML, CSS, JavaScript | Front-end development |
| Jinja2 | HTML templates |
| Docker | Application containerization |
| Docker Compose | Managing application services |
| pytest | Automated testing |
| Playwright | End-to-end testing |
| GitHub Actions | CI/CD automation |
| Trivy | Docker image security scanning |

## Installation and Setup

### 1. Clone the Repository

    git clone https://github.com/dtm2222/module8_is601.git
    cd module8_is601

### 2. Create and Activate a Virtual Environment

    python -m venv venv
    .\venv\Scripts\Activate.ps1

### 3. Install Dependencies

    pip install -r requirements.txt
    python -m playwright install chromium

### 4. Configure JWT Authentication

Generate a JWT secret in PowerShell:

    $env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")

JWT secrets and production database credentials should never be committed to GitHub.

### 5. Run the Application with Docker

    docker compose up -d --build

Docker Compose manages the FastAPI application, PostgreSQL database, and pgAdmin.

## Application Pages

| Page | URL |
|---|---|
| Calculator Dashboard | http://localhost:8000 |
| Registration | http://localhost:8000/register |
| Login | http://localhost:8000/login |
| API Documentation | http://localhost:8000/docs |
| pgAdmin | http://localhost:5050 |

## Database Implementation

The application uses SQLAlchemy and PostgreSQL to manage users and calculations.

### User Model

- User ID
- Username
- Email
- Password hash
- Account creation timestamp

### Calculation Model

- Calculation ID
- First operand
- Second operand
- Calculation type
- Result
- User ID (foreign key)

Each calculation is associated with a specific user through a foreign key. Users can only access and modify calculations associated with their own accounts.

## Authentication

The application uses JSON Web Tokens (JWT) to authenticate users.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /register | Register a new user |
| POST | /login | Authenticate and return a JWT |
| GET | /me | Retrieve authenticated user information |

After successful login, the JWT is stored in browser local storage and included in authenticated API requests. Logging out removes the token.

## BREAD Operations

All calculation BREAD endpoints require JWT authentication.

| Operation | Method | Endpoint | Purpose |
|---|---|---|---|
| Browse | GET | /calculations | Retrieve the user's calculations |
| Read | GET | /calculations/{id} | Retrieve a specific calculation |
| Edit | PUT | /calculations/{id} | Update an existing calculation |
| Add | POST | /calculations | Create and save a calculation |
| Delete | DELETE | /calculations/{id} | Delete a calculation |

Unauthorized requests return HTTP 401. Requests for calculations that do not exist or belong to another user return HTTP 404.

## Front-End Dashboard

The calculator dashboard allows authenticated users to:

- Enter operands and select an operation.
- Calculate and save results.
- Browse their calculation history.
- View individual calculations.
- Edit existing calculations.
- Delete calculations with confirmation.
- Log out of their account.

Client-side and server-side validation prevent invalid calculations, including division by zero.

## Testing

I used pytest and Playwright to verify the functionality and security of the application.

### Local Test Results

| Test Type | Results |
|---|---|
| Full local test suite | 73 passed |
| Calculation integration tests | 14 passed |
| Authentication Playwright tests | 4 passed |
| Dashboard Playwright tests | 7 passed |
| Application package code coverage | 97% |
| Failed tests | 0 |

All 73 tests passed after removing a duplicate unit test file.

### End-to-End Testing

Playwright tests cover:

- Successful registration and login
- Short password validation
- Invalid login credentials
- Authenticated dashboard access
- All five BREAD operations
- Division by zero validation
- Unauthorized access protection
- Logout functionality

Integration tests also verify that users cannot read, edit, or delete another user's calculations.

### Running Tests

Ensure PostgreSQL is running:

    docker compose up -d db

Create a separate test database if it does not already exist:

    docker compose exec db psql -U postgres -c "CREATE DATABASE fastapi_test_db;"

Configure the test database in PowerShell:

    $env:TEST_DATABASE_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/fastapi_test_db"
    $env:DATABASE_URL = $env:TEST_DATABASE_URL

Generate a JWT secret if one is not already configured:

    $env:JWT_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")

Run all tests:

    python -m pytest -v

Run unit tests:

    python -m pytest tests/unit/ -v

Run integration tests:

    python -m pytest tests/integration/ -v

Run Playwright tests:

    python -m pytest tests/e2e/ -v --no-cov

The Playwright fixture automatically starts a dedicated FastAPI test server on port 8001 using the test database. This keeps automated browser testing separate from the main application running on port 8000.

## Docker

Docker is used to containerize the FastAPI application, while Docker Compose manages the application and PostgreSQL services.

Build and run the application:

    docker compose up -d --build

Download the Docker image:

    docker pull dtm2222/module12-fastapi-calculator:latest

The container requires a valid database connection and JWT secret.

## CI/CD Pipeline

The GitHub Actions workflow automates testing, security scanning, and deployment.

The pipeline performs the following steps:

1. Configures a PostgreSQL test database.
2. Installs Python and Playwright dependencies.
3. Generates a JWT secret for testing.
4. Runs unit, integration, and end-to-end tests.
5. Builds the Docker image.
6. Scans the image using Trivy.
7. Deploys the image to Docker Hub after all required checks pass.

GitHub repository secrets are used to securely authenticate with Docker Hub.

## Challenges and What I Learned

One of the biggest challenges in this module was connecting the existing JWT authentication system to the new BREAD operations. I had to update the database model, API endpoints, and front-end interface to ensure that users could only access their own calculations.

I also encountered issues with existing integration and Playwright tests because they were designed for the previous calculator interface. I resolved these issues by updating the tests to support authenticated requests and creating a separate test server on port 8001.

Overall, this module helped me better understand API authorization, database relationships, front-end and back-end communication, and automated testing.

## Project Links

- GitHub Repository: https://github.com/dtm2222/module8_is601
- GitHub Actions: https://github.com/dtm2222/module8_is601/actions
- Docker Hub: https://hub.docker.com/r/dtm2222/module12-fastapi-calculator

## Final Project: Calculation Statistics Dashboard

For my final project, I expanded the calculator application by implementing a reporting dashboard that allows users to analyze their saved calculations.

### New Features

- Total number of calculations
- Average calculation result
- Average first and second operands
- Most frequently used operation
- Visual operation frequency bars
- Automatic statistics updates after adding, editing, or deleting calculations
- Manual statistics refresh
- JWT-protected, user-specific reports

### New API Endpoint

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /reports/calculations | Retrieve authenticated user statistics |

The reporting feature uses existing PostgreSQL records, SQLAlchemy database operations, and a Pydantic response model. No database schema changes were required.

### Final Project Testing

- 3 new unit tests
- 4 new integration tests
- 2 new Playwright end-to-end tests
- 73 local tests passed
- 97% application code coverage
- 0 test failures

Testing verifies report accuracy, empty calculation histories, authentication, user isolation, automatic dashboard updates, and invalid input handling.


