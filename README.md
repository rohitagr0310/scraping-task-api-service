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
- **AI-Powered Embeddings**: Generate vector embeddings for product descriptions using Sentence Transformers.
- **Embedding Model Management**: Version and manage multiple embedding models with activation controls.
- **Background Task Processing**: Asynchronous processing with Celery and Redis.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with asyncpg driver
- **ORM**: SQLAlchemy (async)
- **Migration Tool**: Alembic
- **Configuration**: Pydantic Settings
- **Environment**: python-dotenv
- **Background Tasks**: Celery with Redis broker
- **AI/ML**: Sentence Transformers for text embeddings
- **Containerization**: Docker & Docker Compose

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

#### Docker Compose (with local PostgreSQL)

To run the application, Redis, and Celery services in Docker while keeping PostgreSQL local:

1. **Start local PostgreSQL** and create the database.

2. **Start the services**:
   ```bash
   docker compose up --build
   ```

This will start:

- Redis (port 6379)
- FastAPI application (port 8000)
- Celery worker
- Celery beat (scheduler)

### Production Mode

To run the application in production mode with all services in Docker:

1. **Start all services**:
   ```bash
   docker compose up --build
   ```

## API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## API Endpoints

### Health Endpoints

- `GET /health` - API service health status
- `GET /database-health` - Database connectivity check

## Background Tasks (Celery)

The application uses Celery for asynchronous background processing with Redis as the message broker.

### Available Tasks

- **Product Embeddings Generation**: Automatically generates vector embeddings for preferred product descriptions using the **single active** Sentence Transformers model. Only processes products with `embedding_status='pending'` and runs hourly via Celery Beat.

### Manual Task Execution

You can manually trigger tasks:

```bash
# Generate embeddings for products with pending status
celery -A app.celery_app call app.tasks.generate_product_embeddings
```

## Embedding Model Management

The service supports multiple embedding models for generating vector representations of product descriptions. **Only one model can be active at a time**, and this active model is used for:

- Generating embeddings for new/changed products
- Future user chat interactions (requirements to be implemented)

### Single Active Model Constraint

- **Only one model can be active** at any time
- When activating a model, all others are automatically deactivated
- The active model is used for all embedding generation tasks
- Future chat features will use the active model for user interactions

### Default Model

The system comes with a default Sentence Transformers model (`all-MiniLM-L6-v2`) that generates 384-dimensional embeddings.

### Seeding Default Model

To create the default embedding model:

```bash
python seed_embedding_model.py
```

### Admin API Endpoints

Embedding models can be managed via admin-only endpoints:

- `GET /admin/embedding-models/active` - Get the currently active model
- `POST /admin/embedding-models` - Create new embedding model (can set as active)
- `GET /admin/embedding-models` - List all embedding models
- `PUT /admin/embedding-models/{id}` - Update model (can activate/deactivate)
- `DELETE /admin/embedding-models/{id}` - Soft delete embedding model

### Embedding Status Tracking

Products have an `embedding_status` field that tracks the state of embedding generation:

- `pending`: Embeddings need to be generated or regenerated
- `completed`: Embeddings have been successfully generated
- `failed`: Embedding generation failed

The status is automatically reset to `pending` when product preferences change, triggering regeneration with the new preferred description.

## Project Structure

```
scraping-task-api-service/
├── alembic.ini                # Alembic configuration
├── pyproject.toml             # Project dependencies and configuration
├── pytest.ini                 # Pytest configuration
├── README.md                  # This file
├── seed_db.py                 # Script to seed initial data (admin user, models)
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
│   │   ├── blacklisted_token.py
│   │   ├── change_preference_log.py
│   │   ├── embedding_models.py # Embedding model definitions
│   │   ├── enums.py
│   │   ├── product_descriptions.py
│   │   ├── product_embeddings.py # Product embedding storage
│   │   ├── products.py
│   │   ├── scraper_runs_metadata.py
│   │   └── user.py
│   ├── schemas/               # Pydantic request/response schemas
│   │   ├── activity_log_schemas.py
│   │   ├── auth_schemas.py
│   │   ├── base_schemas.py
│   │   ├── change_preference_log_schemas.py
│   │   ├── embedding_model_schemas.py # Embedding model schemas
│   │   ├── product_schemas.py
│   │   ├── scraper_runs_metadata_schemas.py
│   │   └── user_schemas.py
│   ├── services/              # Business logic services
│   │   ├── activity_log_service.py
│   │   ├── auth_service.py
│   │   ├── change_preference_log_service.py
│   │   ├── embedding_model_service.py # Embedding model business logic
│   │   ├── product_service.py
│   │   ├── scraper_runs_metadata_service.py
│   │   └── user_service.py
│   ├── tasks/                 # Celery background tasks
│   │   └── generate_product_embeddings.py # Embedding generation task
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

### Seeding Initial Data

To create the default admin user and the default embedding model, run the following scripts:

```bash
python seed_db.py
```

This creates:

- **Username**: `admin`
- **Password**: `admin123`
- **Role**: `admin`

and creates:

- **Name**: `all-MiniLM-L6-v2`
- **Model Path**: `sentence-transformers/all-MiniLM-L6-v2`
- **Dimensions**: `384`
