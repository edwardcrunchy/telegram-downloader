from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired


class DownloadRunForm(FlaskForm):
    channel = StringField("Channel", validators=[DataRequired()])
    submit = SubmitField("Start download")
