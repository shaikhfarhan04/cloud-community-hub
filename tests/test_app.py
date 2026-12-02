
import pytest
from app import create_app
from app.extensions import db
from app.models import Category, User


@pytest.fixture()
def client():
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "SQLALCHEMY_DATABASE_URI": "sqlite://",
        "WTF_CSRF_ENABLED": False,
    })

    with app.app_context():
        db.create_all()
        db.session.add(Category(name="AWS"))
        db.session.commit()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_register_user(client):
    response = client.post("/auth/register", data={
        "full_name": "Test Student",
        "email": "student@example.com",
        "password": "strong-password-123",
        "confirm_password": "strong-password-123",
        "user_type": "student",
        "skills": "AWS, Python",
        "experience_years": "0",
    }, follow_redirects=True)

    assert response.status_code == 200

    with client.application.app_context():
        user = User.query.filter_by(
            email="student@example.com"
        ).first()

        assert user is not None
        assert user.password_hash != "strong-password-123"
        assert user.check_password("strong-password-123")


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"
