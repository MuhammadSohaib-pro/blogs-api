import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

TEST_DATABASE_URL = "postgresql+psycopg2://sohaib@localhost/blogsdb_test"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.create_all(bind=engine)   # create tables
    yield
    Base.metadata.drop_all(bind=engine)     # drop everything after each test


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# ── helpers ──────────────────────────────────────────────────────────────────

def get_token(email: str, password: str) -> str:
    """Helper: Register a user and return their auth token"""
    client.post("/auth/register", json={"email":email, "password": password})
    response = client.post("/auth/login", json={"email":email, "password": password})
    return response.json()["access_token"]

# ── tests ────────────────────────────────────────────────────────────────────

def test_register_success():
    response = client.post("/auth/register", json={
        "email": "testuser4@example.com",
        "password": "secret123"
    })
    assert response.status_code == 201 # Check that the response status code is 201 (Created)
    assert response.json() == {"message": "User registered successfully!"}


def test_register_duplicate_email():
    # Register the same email twice — second should fail
    client.post("/auth/register", json={
        "email": "duplicate1@example.com",
        "password": "secret123"
    })
    response = client.post("/auth/register", json={
        "email": "duplicate1@example.com",
        "password": "secret123"
    })
    assert response.status_code == 400 # Check that the response status code is 400 (Bad Request)


def test_login_success():
    client.post("/auth/register", json={
        "email": "logintest1@example.com",
        "password": "secret123"
    })
    response = client.post("/auth/login", json={
        "email": "logintest1@example.com",
        "password": "secret123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer" # Check that the token type is bearer


def test_login_wrong_password():
    response = client.post("/auth/login", json={
        "email": "logintest1@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401


def test_get_posts_public():
    response = client.get("/posts")
    assert response.status_code == 200
    assert isinstance(response.json(), list) # Check that the response is a list of posts

def test_create_post():
    token = get_token(email="poster1@example.com", password="Paster@123")
    response =  client.post("/posts",
        json={"title": "My Post", "content": "Hello world"},
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "My Post"
    assert "user_id" in data # Check that the response contains this key or not


def test_create_post_no_token():
    response = client.post("/posts",
        json={"title": "My Post", "content": "Hello world"}
    )
    assert response.status_code == 401


def test_delete_own_comment():
    token = get_token("commenter1@example.com", "secret123")
    headers = {"Authorization": f"Bearer {token}"}

    # Create a post first
    post = client.post("/posts",
        json={"title": "Post for comment", "content": "content"},
        headers=headers
    ).json()

    # Add a comment
    comment = client.post(f"/posts/{post['id']}/comments",
        json={"comment": "my comment"},
        headers=headers
    ).json()

    # Delete own comment — should be 204
    response = client.delete(f"/posts/{post['id']}/comments/{comment['id']}",
        headers=headers
    )
    assert response.status_code == 204


def test_delete_other_users_comment():
    # User 1 creates post and comment
    token1 = get_token("owner1@example.com", "secret123")
    token2 = get_token("intruder1@example.com", "secret123")

    post = client.post("/posts",
        json={"title": "Owner post", "content": "content"},
        headers={"Authorization": f"Bearer {token1}"}
    ).json()

    comment = client.post(f"/posts/{post['id']}/comments",
        json={"comment": "owner comment"},
        headers={"Authorization": f"Bearer {token1}"}
    ).json()

    # User 2 tries to delete User 1's comment — should be 403
    response = client.delete(f"/posts/{post['id']}/comments/{comment['id']}",
        headers={"Authorization": f"Bearer {token2}"}
    )
    assert response.status_code == 403
