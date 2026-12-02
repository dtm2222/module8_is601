# FastAPI Calculator — PostgreSQL, JWT Authentication & CI/CD

## Project Overview

This project is a web-based calculator built using Python and FastAPI. Throughout the previous modules, I expanded the application by adding database functionality, user management, automated testing, Docker, and a CI/CD pipeline.

In this module, I implemented JWT authentication and created registration and login pages that allow users to securely create accounts, log in, and access authenticated functionality.

## Features

- Web-based calculator using FastAPI
- Addition, subtraction, multiplication, and division
- PostgreSQL database integration
- SQLAlchemy models and database operations
- Pydantic input validation
- Argon2 password hashing
- JWT authentication and token expiration
- User registration and login pages
- Client-side form validation
- Protected API endpoint
- Login and logout functionality
- Calculation BREAD operations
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
| PyJWT | JWT generation and validation |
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
| Calculator | http://localhost:8000 |
| Registration | http://localhost:8000/register |
| Login | http://localhost:8000/login |
| API Documentation | http://localhost:8000/docs |
| pgAdmin | http://localhost:5050 |

## Database Implementation

The application uses SQLAlchemy and PostgreSQL to manage users and calculations.

The User model includes:

- Username
- Email
- Password hash
- Account creation timestamp

Pydantic schemas validate user information, while Argon2 securely hashes passwords before they are stored in the database.

## Authentication

The application uses JSON Web Tokens (JWT) to authenticate users.

- POST /register — Creates a new user account.
- POST /login — Validates credentials and returns a JWT.
- GET /me — Returns authenticated user information.

The registration page validates email addresses, password length, and password confirmation.

After a successful login, the JWT is stored in browser local storage and included in authenticated API requests. Tokens expire after 30 minutes. Logging out removes the token from local storage.

## Testing

I used pytest and Playwright to verify the functionality of the application.

### Local Test Results

| Test Type | Results |
|---|---|
| Full test suite | 68 passed |
| Authentication Playwright tests | 4 passed |
| Overall code coverage | 92% |
| Failed tests | 0 |

### Playwright Authentication Tests

- Successful user registration
- Successful user login
- Short password validation
- Invalid login credentials and HTTP 401 response

### Running Tests

Stop the application container while keeping PostgreSQL running:

    docker compose stop web

Create a separate test database if it does not already exist:

    docker compose exec db psql -U postgres -c "CREATE DATABASE fastapi_test_db;"

Configure the test database in PowerShell:

    $env:TEST_DATABASE_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/fastapi_test_db"
    $env:DATABASE_URL = $env:TEST_DATABASE_URL

Run all tests:

    python -m pytest tests/ -v

Run the authentication Playwright tests:

    python -m pytest tests/e2e/test_auth.py -v --no-cov

The Playwright test fixture automatically starts the FastAPI server.

## Docker

Docker is used to containerize the FastAPI application and Docker Compose manages the application alongside PostgreSQL.

Build the application:

    docker compose up -d --build

Download the Docker image:

    docker pull dtm2222/module12-fastapi-calculator:latest

The container requires a valid database connection and JWT secret for authentication functionality.

## CI/CD Pipeline

The GitHub Actions workflow automates testing, security scanning, and deployment.

The pipeline performs the following steps:

1. Configures a PostgreSQL test database.
2. Installs Python and Playwright dependencies.
3. Configures a JWT secret for testing.
4. Runs unit, integration, and end-to-end tests.
5. Builds the Docker image.
6. Scans the image using Trivy.
7. Deploys the image to Docker Hub after the required checks pass.

GitHub repository secrets are used to securely authenticate with Docker Hub.

## Challenges and What I Learned

One of the biggest challenges in this module was getting JWT authentication, PostgreSQL, and Docker to work together. I encountered database connection issues because the application container was attempting to connect to PostgreSQL through localhost instead of the Docker database service.

After updating the environment variables and database connection, I was able to successfully register and authenticate users inside Docker.

This module helped me better understand how front-end applications communicate with APIs, how JWT authentication works, and how Playwright can automate testing of user interactions.

## Project Links

**GitHub Repository:** https://github.com/dtm2222/module8_is601

**Docker Hub Repository:** https://hub.docker.com/r/dtm2222/module12-fastapi-calculator