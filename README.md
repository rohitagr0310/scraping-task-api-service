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

- `GET /` - Welcome message with service information
- `GET /health` - API service health status
- `GET /database-health` - Database connectivity check

### Scraping Tasks (Future Implementation)

- `GET /api/v1/tasks` - List all scraping tasks
- `POST /api/v1/tasks` - Create a new scraping task
- `GET /api/v1/tasks/{task_id}` - Get specific task details
- `PUT /api/v1/tasks/{task_id}` - Update a scraping task
- `DELETE /api/v1/tasks/{task_id}` - Delete a scraping task

## Project Structure

```
scraping-task-api-service/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── core/
│   │   ├── config.py          # Application configuration
│   │   └── database.py        # Database connection and session management
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/     # API endpoint definitions
│   ├── models/                # SQLAlchemy database models
│   ├── schemas/               # Pydantic request/response schemas
│   ├── services/              # Business logic services
│   └── middlewares/           # Custom middleware
├── migrations/                # Database migration files
├── tests/                     # Test suite
├── .env                       # Environment variables (gitignored)
├── .env.example               # Environment template
├── pyproject.toml             # Project dependencies and configuration
├── alembic.ini               # Alembic configuration
└── README.md                 # This file
```

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_main.py
```

## Development

### Code Formatting

```bash
# Install development dependencies
pip install black isort flake8 mypy

# Format code
black .
isort .

# Lint code
flake8 .
mypy .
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

## Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY pyproject.toml .
RUN pip install -e .

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

```yaml
version: "3.8"
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URI=postgresql+asyncpg://user:pass@db:5432/scraping_tasks_db
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=scraping_tasks_db
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 style guidelines
- Write tests for new features
- Update documentation as needed
- Use type hints for all functions
- Keep commit messages clear and descriptive

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues:

- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the FastAPI documentation: https://fastapi.tiangolo.com/

---

**Note**: This service is currently in development. The scraping task CRUD endpoints are planned for future implementation.
