"""Test set-up for ITS Flow.

The tests do not use the real PostgreSQL database. Each test gets a fresh
SQLite database in memory with a small amount of sample data, so the tests
can run anywhere (including GitHub Actions) and never change real tickets.
"""
from datetime import datetime

import pytest
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.models import Department, ITUser, Ticket

TEST_PASSWORD = "TestPass123!"


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,       # forms can be posted without a CSRF token
        "SECRET_KEY": "test-secret-key",
        "SQLALCHEMY_DATABASE_URI": "sqlite://",   # temporary database in memory
    })
    with app.app_context():
        db.create_all()
        finance = Department(department_name="Finance")
        aoife = ITUser(full_name="Aoife Byrne", username="abyrne",
                       password_hash=generate_password_hash(TEST_PASSWORD))
        db.session.add_all([finance, aoife])
        db.session.commit()
        db.session.add(Ticket(staff_name="Mary O'Brien", department_id=finance.department_id,
                              description="Excel keeps crashing.", status="Open",
                              created_at=datetime(2026, 10, 1, 9, 12)))
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    # A test browser for the app
    return app.test_client()


@pytest.fixture
def logged_in_client(client):
    # A test browser that has already logged in as an IT Desk user
    client.post("/login", data={"username": "abyrne", "password": TEST_PASSWORD})
    return client
