from functools import wraps

from flask import Blueprint, flash, redirect, render_template, session, url_for
from werkzeug.security import check_password_hash

from app import db
from app.forms import LoginForm, TicketForm
from app.models import Department, ITUser, Ticket

bp = Blueprint("main", __name__)


def login_required(view):
    """Only let logged in IT Desk users open a page, send everyone else to the login page."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "it_user_id" not in session:
            flash("Please log in to see the IT Desk pages.")
            return redirect(url_for("main.login"))
        return view(*args, **kwargs)
    return wrapped


@bp.route("/")
def index():
    return render_template("index.html")


@bp.route("/about")
def about():
    return render_template("about.html")


# Functionality 1: Staff log a ticket (INSERT into ticket)
@bp.route("/log", methods=["GET", "POST"])
def log_ticket():
    form = TicketForm()
    form.department.choices = [(0, "Choose your department")] + [
        (d.department_id, d.department_name)
        for d in Department.query.order_by(Department.department_name)
    ]
    if form.validate_on_submit():
        ticket = Ticket(staff_name=form.staff_name.data.strip(),
                        department_id=form.department.data,
                        description=form.description.data.strip())
        db.session.add(ticket)
        db.session.commit()
        return redirect(url_for("main.ticket_sent", ticket_id=ticket.ticket_id))
    return render_template("log_ticket.html", form=form)


@bp.route("/sent/<int:ticket_id>")
def ticket_sent(ticket_id):
    ticket = db.get_or_404(Ticket, ticket_id)
    return render_template("ticket_sent.html", ticket=ticket)


# Functionality 2: IT Desk views all tickets and opens one (SELECT with joins)
@bp.route("/dashboard")
@login_required
def dashboard():
    tickets = Ticket.query.order_by(Ticket.created_at.desc()).all()
    return render_template("dashboard.html", tickets=tickets)


@bp.route("/ticket/<int:ticket_id>")
@login_required
def ticket_detail(ticket_id):
    ticket = db.get_or_404(Ticket, ticket_id)
    return render_template("ticket_detail.html", ticket=ticket)


# Functionality 3: IT Desk login (checks the password against the hash in it_user)
@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = ITUser.query.filter_by(username=form.username.data.strip()).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            session.clear()
            session["it_user_id"] = user.it_user_id
            session["it_user_name"] = user.full_name
            flash(f"Welcome back, {user.full_name}.")
            return redirect(url_for("main.dashboard"))
        flash("Wrong username or password.")
    return render_template("login.html", form=form)


@bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("main.index"))
