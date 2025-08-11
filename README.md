# local-services

**local-services** is a backend service built with **FastAPI** providing RESTful APIs for local services app (e.g. cafes, barbershops, etc).  
It features JWT authentication, PostgreSQL database integration, Docker-based deployment, and an interactive OpenAPI documentation.

![Python](https://img.shields.io/badge/python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-async-success)
![Docker](https://img.shields.io/badge/docker-ready-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)

---

## 🚀 Features

- **Authentication**: JWT access/refresh tokens
- **File Storage**: AWS S3 integration
- **Database**: Asynchronous SQLAlchemy 2.0 + PostgreSQL
- **API**: Fully documented with OpenAPI/Swagger
- **Security**: OAuth2 (in progress), CORS configuration
- **DevOps**: Docker & Docker Compose setup
- **Utilities**: Structured logging with Loguru

---

## Getting Started

This project is built with FastAPI. Follow the steps below to set up, run, and contribute to the project.

### Prerequisites

Make sure you have the following installed on your system:

- Python 3.13+
- Docker & Docker Compose
- PostgreSQL (or use Docker for database)
- Git

### Installation

1. Clone the repository:
   ```sh
   git clone https://github.com/troubleShooter239/local-services.git
   cd local-services
   ```
2. Create a virtual environment and activate it:
   ```sh
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. Install dependencies:
   ```sh
   pip install -r requirements/dev.txt
   ```
4. Configure environment variables by creating a `.env` file using .env-example:
   ```ini
   DATABASE_URL=postgresql://user:password@localhost:5432/db
   SECRET_KEY=your_secret_key
   ```

### Running the Application

#### With Docker

```sh
docker-compose up -d
```

#### Without Docker

Start the application:

```sh
hypercorn src.main:app --bind 0.0.0.0:8000 --reload --log-level debug
```

The API will be available at `http://localhost:8000`.

### API Documentation

FastAPI provides interactive API docs:

- OpenAPI: [http://localhost:8000/docs](http://localhost:8000/docs)

### Contributing

#### Git Workflow Rules

- **Main branch (`main`)**: Do not push directly to `main`. Only the repository owner can merge pull requests into this branch.
- **Development branch (`dev`)**: You can push changes here, but the recommended workflow is:
  1. Create a feature branch:
     ```sh
     git checkout -b feature-authorization
     ```
  2. Add changes and commit:
     ```sh
     git add .
     git commit -m "Add authorization logic"
     ```
  3. Push the feature branch:
     ```sh
     git push origin feature-authorization
     ```
  4. Create a merge request to `dev` branch and get it reviewed.

#### 🔧 Branch Naming Convention

```sh
<task>/<task-id>-<short-summary>
```

| **Type**    | **Branch Example**               | **Description**                               |
| ----------- | -------------------------------- | --------------------------------------------- |
| `feature/`  | `feature/234-add-payment-method` | New feature development                       |
| `bugfix/`   | `bugfix/321-fix-incorrect-price` | Bug fixes found during development or QA      |
| `hotfix/`   | `hotfix/001-fix-prod-crash`      | Critical fixes for production                 |
| `release/`  | `release/2.1.0`                  | Preparing a new version for release           |
| `chore/`    | `chore/update-readme`            | Routine tasks that don't affect functionality |
| `refactor/` | `refactor/clean-auth-service`    | Code restructuring without changing behavior  |
| `test/`     | `test/add-unit-tests-login`      | Adding or updating tests                      |
| `docs/`     | `docs/add-api-docs`              | Documentation updates                         |

### Deployment

Deployment is automatically starting after merging in main branch.
