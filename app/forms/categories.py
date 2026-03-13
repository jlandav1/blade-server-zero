from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Regexp
from forms.validators import validate_no_special_chars

class CreateCategoryForm(FlaskForm):
     """Form for create user"""
     category_name = StringField('Category Name', validators=[
        DataRequired(),
        Length(min=1, max=40),
        validate_no_special_chars],
        filters=[lambda x: x.strip() if x else x])
     category_description = StringField('Description', validators=[
        DataRequired(),
        Length(min=1, max=255)],
        filters=[lambda x: x.strip() if x else x])
     submit = SubmitField('Add Category')

class UpdateCategoryForm(FlaskForm):
     """Form for create user"""
     category_name = StringField('Category Name', validators=[
        DataRequired(),
        Length(min=1, max=40),
        validate_no_special_chars],
        filters=[lambda x: x.strip() if x else x])
     category_description = StringField('Description', validators=[
        DataRequired(),
        Length(min=1, max=255)],
        filters=[lambda x: x.strip() if x else x])
     submit = SubmitField('Update')
