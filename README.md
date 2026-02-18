# User Management API (PRODIGY_BD_02)

A robust RESTful API built with FastAPI for managing user data. This project demonstrates CRUD operations, database integration with SQLite and SQLAlchemy, and data validation using Pydantic.

## Features

- **User Management**: Create, Read, Update, and Delete (CRUD) users.
- **Search Functionality**: Filter users by name, email, or age.
- **Data Validation**: Ensures data integrity with Pydantic models (e.g., valid email format, age limits).
- **Database**: Persistent storage using SQLite with SQLAlchemy ORM.
- **API Documentation**: Interactive API docs provided by Swagger UI.

## Tech Stack

- **Framework**: [FastAPI](https://fastapi.tiangolo.com/)
- **Database**: SQLite
- **ORM**: [SQLAlchemy](https://www.sqlalchemy.org/)
- **Validation**: [Pydantic](https://docs.pydantic.dev/)
- **Server**: Uvicorn

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/apex-parzival/PRODIGY_BD_02.git
    cd PRODIGY_BD_02
    ```

2.  **Create a virtual environment (optional but recommended):**
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # macOS/Linux
    source .venv/bin/activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Run the application:**
    ```bash
    uvicorn main:app --reload
    ```
    The API will be available at `http://127.0.0.1:8000`.

2.  **Access API Documentation:**
    - Swagger UI: `http://127.0.0.1:8000/docs`
    - ReDoc: `http://127.0.0.1:8000/redoc`

## API Endpoints

### Users

-   `GET /users`: List all users (supports search query param `search`).
-   `POST /users`: Create a new user.
-   `GET /users/{user_id}`: Retrieve a specific user by ID.
-   `PUT /users/{user_id}`: Update a user's information.
-   `DELETE /users/{user_id}`: Delete a user.

### Static

-   `GET /`: Serves the static `index.html` file.
