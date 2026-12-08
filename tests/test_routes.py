"""Tests for every route in app/routes.py."""
from app import db
from app.models import Ticket
from tests.conftest import TEST_PASSWORD


# Basic pages: Home and About us

def test_index_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Who are you?" in response.data


def test_about_page(client):
    response = client.get("/about")
    assert response.status_code == 200
    assert b"About ITS Flow" in response.data


# Functionality 1: Staff log a ticket

def test_log_ticket_page_loads(client):
    response = client.get("/log")
    assert response.status_code == 200
    assert b"Log a ticket" in response.data
    assert b"Finance" in response.data   # department list comes from the database


def test_log_ticket_saves_ticket(client, app):
    response = client.post("/log", data={"staff_name": "John Doyle", "department": 1,
                                         "description": "Cannot connect to the VPN."},
                           follow_redirects=True)
    assert response.status_code == 200
    assert b"Your ticket has been sent to the IT Desk" in response.data
    with app.app_context():
        ticket = Ticket.query.filter_by(staff_name="John Doyle").first()
        assert ticket is not None
        assert ticket.status == "Open"


def test_log_ticket_needs_all_fields(client, app):
    response = client.post("/log", data={"staff_name": "", "department": 0, "description": ""})
    assert response.status_code == 200
    assert b"Choose your department." in response.data
    with app.app_context():
        assert Ticket.query.count() == 1   # only the sample ticket, nothing new saved


def test_ticket_sent_page(client):
    response = client.get("/sent/1")
    assert response.status_code == 200
    assert b"ITS-0001" in response.data


def test_ticket_sent_unknown_ticket(client):
    response = client.get("/sent/999")
    assert response.status_code == 404


# Functionality 2: IT Desk dashboard and ticket detail

def test_dashboard_needs_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_dashboard_lists_tickets(logged_in_client):
    response = logged_in_client.get("/dashboard")
    assert response.status_code == 200
    assert b"All tickets" in response.data
    assert b"ITS-0001" in response.data
    assert b"Mary O&#39;Brien" in response.data


def test_ticket_detail_needs_login(client):
    response = client.get("/ticket/1")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_ticket_detail_page(logged_in_client):
    response = logged_in_client.get("/ticket/1")
    assert response.status_code == 200
    assert b"Excel keeps crashing." in response.data
    assert b"Not assigned yet" in response.data


def test_ticket_detail_unknown_ticket(logged_in_client):
    response = logged_in_client.get("/ticket/999")
    assert response.status_code == 404


# Functionality 3: IT Desk login and logout

def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert b"IT Desk login" in response.data


def test_login_correct_details(client):
    response = client.post("/login", data={"username": "abyrne", "password": TEST_PASSWORD},
                           follow_redirects=True)
    assert response.status_code == 200
    assert b"Welcome back, Aoife Byrne." in response.data
    with client.session_transaction() as session:
        assert session["it_user_id"] == 1


def test_login_wrong_password(client):
    response = client.post("/login", data={"username": "abyrne", "password": "wrong"})
    assert response.status_code == 200
    assert b"Wrong username or password." in response.data
    with client.session_transaction() as session:
        assert "it_user_id" not in session


def test_login_unknown_user(client):
    response = client.post("/login", data={"username": "nobody", "password": TEST_PASSWORD})
    assert response.status_code == 200
    assert b"Wrong username or password." in response.data


def test_logout(logged_in_client):
    response = logged_in_client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"You have been logged out." in response.data
    with logged_in_client.session_transaction() as session:
        assert "it_user_id" not in session


# Functionality 4: IT Desk updates a ticket

def test_update_ticket(logged_in_client, app):
    response = logged_in_client.post("/ticket/1", data={"status": "In Progress", "assigned_to": 1},
                                     follow_redirects=True)
    assert response.status_code == 200
    assert b"Ticket ITS-0001 updated." in response.data
    with app.app_context():
        ticket = db.session.get(Ticket, 1)
        assert ticket.status == "In Progress"
        assert ticket.assignee.username == "abyrne"


def test_update_ticket_unassign(logged_in_client, app):
    logged_in_client.post("/ticket/1", data={"status": "Open", "assigned_to": 1})
    logged_in_client.post("/ticket/1", data={"status": "Resolved", "assigned_to": 0})
    with app.app_context():
        ticket = db.session.get(Ticket, 1)
        assert ticket.status == "Resolved"
        assert ticket.assigned_to is None


def test_update_ticket_rejects_unknown_status(logged_in_client, app):
    response = logged_in_client.post("/ticket/1", data={"status": "Finished", "assigned_to": 0})
    assert response.status_code == 200
    assert b"Not a valid choice" in response.data
    with app.app_context():
        assert db.session.get(Ticket, 1).status == "Open"


def test_update_ticket_needs_login(client, app):
    response = client.post("/ticket/1", data={"status": "Resolved", "assigned_to": 0})
    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(Ticket, 1).status == "Open"
