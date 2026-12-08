from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length


class TicketForm(FlaskForm):
    staff_name = StringField("Name", validators=[DataRequired(), Length(max=50)])
    department = SelectField("Department", coerce=int,
                             validators=[DataRequired(message="Choose your department.")])
    description = TextAreaField("Issue description", validators=[DataRequired(), Length(max=1000)])
    submit = SubmitField("Send ticket")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(max=30)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")


class UpdateTicketForm(FlaskForm):
    status = SelectField("Status", choices=["Open", "In Progress", "Resolved"])
    assigned_to = SelectField("Assign to", coerce=int)
    submit = SubmitField("Save changes")
