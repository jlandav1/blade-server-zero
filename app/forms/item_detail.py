from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, DecimalField, IntegerField, SubmitField, FileField
from wtforms.validators import DataRequired, Length
from utils import FileAllowed, validate_category_and_subcategory

class ItemDetailForm(FlaskForm):
    """Form for viewing and updating item details including images"""
    item_name = StringField('Item Name', validators=[DataRequired(), Length(min=1, max=80)], filters=[lambda x: x.strip() if x else x])
    description = StringField('Description', validators=[DataRequired(), Length(min=1, max=255)], filters=[lambda x: x.strip() if x else x])
    price = StringField('Price', validators=[DataRequired()], filters=[lambda x: x.strip() if x else x])
    quantity_in_stock = IntegerField('Quantity in Stock', validators=[DataRequired()])
    
    category_id = SelectField('Category', choices=[], coerce=int, validators=[DataRequired(), validate_category_and_subcategory])
    subcategory_id = SelectField('Subcategory', choices=[], coerce=int, validators=[DataRequired(), validate_category_and_subcategory])
    

    image1 = FileField('Image 1', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')
    ])
    image2 = FileField('Image 2', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')
    ])
    image3 = FileField('Image 3', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')
    ])
    image4 = FileField('Image 4', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')
    ])
    
    submit = SubmitField('Save Changes')