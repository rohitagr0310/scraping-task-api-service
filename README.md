# Scraping Task API Service

A robust REST API service for managing data that has been scraped from various sources. Built with FastAPI, this service provides endpoints for creating, retrieving, updating, and soft deleting products and users. It integrates with a PostgreSQL database using SQLAlchemy ORM and supports asynchronous operations for high performance.

## Features

- **CRUD Operations**: Create, read, update, and soft delete products and users.
- **Asynchronous Database Access**: Utilizes asyncpg driver for efficient database interactions.
- **JWT Authentication**: Secure endpoints with JSON Web Tokens.
- **Pydantic Validation**: Ensures data integrity with Pydantic models.
- **Database Migrations**: Manage database schema changes with Alembic.
- **Comprehensive API Documentation**: Automatically generated Swagger UI and ReDoc documentation.
- **Health Check Endpoints**: Monitor API and database health status.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with asyncpg driver
- **ORM**: SQLAlchemy (async)
- **Migration Tool**: Alembic
- **Configuration**: Pydantic Settings
- **Environment**: python-dotenv

## Prerequisites

- PostgreSQL database installed and running
- UV installed for running the FastAPI application

## Installation

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd scraping-task-api-service
   ```

2. **Create virtual environment**:

   ```bash
   uv init
   uv venv
   source .venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
    uv sync
   ```

## Database Setup

1. **Create PostgreSQL database**:

   ```sql
   CREATE DATABASE scraping_tasks_db;
   ```

2. **Run database migrations**:

   ```bash
   # Apply migrations
   alembic upgrade head
   ```

## Running the Application

### Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

The API will be available at: `http://localhost:8000`

## API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## API Endpoints

### Health Endpoints

- `GET /health` - API service health status
- `GET /database-health` - Database connectivity check

## Project Structure

```
scraping-task-api-service/
├── alembic.ini                # Alembic configuration
├── pyproject.toml             # Project dependencies and configuration
├── pytest.ini                 # Pytest configuration
├── README.md                  # This file
├── seed_admin.py              # Script to seed admin user
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI application entry point
│   ├── api/
│   │   └── v1/                # API version 1 endpoints
│   ├── core/
│   │   ├── config.py          # Application configuration
│   │   ├── constants.py       # Application constants
│   │   ├── exceptions.py      # Custom exceptions
│   │   └── responses.py       # Response utilities
│   ├── database/
│   │   └── database.py        # Database connection and session management
│   ├── middlewares/
│   │   ├── __init__.py
│   │   └── auth.py            # Authentication middleware
│   ├── models/                # SQLAlchemy database models
│   │   ├── __init__.py
│   │   ├── activity_log.py
│   │   ├── change_preference_log.py
│   │   ├── enums.py
│   │   ├── product_descriptions.py
│   │   ├── products.py
│   │   ├── scraper_runs_metadata.py
│   │   └── user.py
│   ├── schemas/               # Pydantic request/response schemas
│   │   ├── activity_log_schemas.py
│   │   ├── auth_schemas.py
│   │   ├── base_schemas.py
│   │   ├── change_preference_log_schemas.py
│   │   ├── product_schemas.py
│   │   ├── scraper_runs_metadata_schemas.py
│   │   └── user_schemas.py
│   ├── services/              # Business logic services
│   │   ├── activity_log_service.py
│   │   ├── auth_service.py
│   │   ├── change_preference_log_service.py
│   │   ├── product_service.py
│   │   ├── scraper_runs_metadata_service.py
│   │   └── user_service.py
│   └── utils/                 # Utility functions
│       ├── auth.py
│       └── error_formatter.py
├── migrations/                # Database migration files
│   ├── env.py
│   ├── README
│   ├── script.py.mako
│   └── versions/
├── tests/                     # Test suite
│   ├── conftest.py
│   ├── test_activity_logs.py
│   ├── test_auth.py
│   ├── test_change_preference_logs.py
│   ├── test_products.py
│   ├── test_scraper_runs.py
│   └── test_users.py
└── .env                       # Environment variables (gitignored)
```

### Database Migrations

```bash
# Create new migration
alembic revision -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Seeding Admin User

To create the default admin user:

```bash
python seed_admin.py
```

This creates:

- **Username**: `admin`
- **Password**: `admin123`
- **Role**: `admin`
