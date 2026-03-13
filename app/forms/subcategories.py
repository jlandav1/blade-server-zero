from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, HiddenField
from wtforms.validators import DataRequired, Email, Length, EqualTo, Regexp

class CreateSubcategoryForm(FlaskForm):
   """Form for create Subcategory"""
   subcategory_name = StringField('Subcategory Name', validators=[
      DataRequired(),
      Length(min=1, max=40)],
      filters=[lambda x: x.strip() if x else x])
   subcategory_description = StringField('Description', validators=[
      DataRequired(),
      Length(min=1, max=40)],
      filters=[lambda x: x.strip() if x else x])
   submit = SubmitField('Add Subcategory')

class UpdateSubcategoryForm(FlaskForm):
   """Form for update subcategory"""
   subcategory_name = StringField('Subcategory Name', validators=[
      DataRequired(),
      Length(min=1, max=40)],
      filters=[lambda x: x.strip() if x else x])
   subcategory_description = StringField('Description', validators=[
      DataRequired(),
      Length(min=1, max=40)],
      filters=[lambda x: x.strip() if x else x])
   submit = SubmitField('Update')