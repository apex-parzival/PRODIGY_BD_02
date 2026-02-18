import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from main import app, get_db
from models import Base
import models

# Setup in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_db():
    # Clear tables before each test
    sess = TestingSessionLocal()
    sess.query(models.UserDB).delete()
    sess.commit()
    sess.close()

def test_create_user():
    response = client.post("/users", json={"name": "Alice", "email": "alice@example.com", "age": 30})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Alice"
    assert data["email"] == "alice@example.com"
    assert "id" in data
    return data["id"]

def test_read_user():
    # Manually create user
    response_create = client.post("/users", json={"name": "Bob", "email": "bob@example.com", "age": 25})
    user_id = response_create.json()["id"]
    
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Bob"

def test_read_users():
    client.post("/users", json={"name": "User1", "email": "user1@example.com", "age": 20})
    client.post("/users", json={"name": "User2", "email": "user2@example.com", "age": 22})
    
    response = client.get("/users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

def test_search_users():
    client.post("/users", json={"name": "Alice Search", "email": "alice@search.com", "age": 20})
    client.post("/users", json={"name": "Bob Builds", "email": "bob@builds.com", "age": 25})
    client.post("/users", json={"name": "Charlie", "email": "charlie@check.com", "age": 30})

    # Search by name
    response = client.get("/users?search=Alice")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Alice Search"

    # Search by email
    response = client.get("/users?search=builds.com")
    # Note: sqlite in-memory might behave differently with case sensitivity depending on OS/version,
    # but application logic handles loose search.
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Bob Builds"

    # Search by age
    response = client.get("/users?search=30")
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Charlie"
    
    # Search no match
    response = client.get("/users?search=XYZ")
    assert len(response.json()) == 0

def test_update_user():
    # Create user
    response_create = client.post("/users", json={"name": "Charlie", "email": "charlie@example.com", "age": 30})
    user_id = response_create.json()["id"]
    
    # Update user
    response = client.put(f"/users/{user_id}", json={"name": "Charlie Updated", "email": "charlie@example.com", "age": 31})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Charlie Updated"
    assert data["age"] == 31

def test_delete_user():
    # Create user
    response_create = client.post("/users", json={"name": "Dave", "email": "dave@example.com", "age": 40})
    user_id = response_create.json()["id"]
    
    # Delete user
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 204
    
    # Verify deletion
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 404

def test_create_user_invalid_email():
    response = client.post("/users", json={"name": "Eve", "email": "invalid-email", "age": 25})
    assert response.status_code == 422

def test_create_user_duplicate_email():
    client.post("/users", json={"name": "Frank", "email": "frank@example.com", "age": 20})
    response = client.post("/users", json={"name": "Frank 2", "email": "frank@example.com", "age": 22})
    assert response.status_code == 400

def test_create_user_age_too_low():
    response = client.post("/users", json={"name": "Kid", "email": "kid@example.com", "age": 9})
    assert response.status_code == 422

def test_create_user_age_too_high():
    response = client.post("/users", json={"name": "Elder", "email": "elder@example.com", "age": 100})
    assert response.status_code == 422
