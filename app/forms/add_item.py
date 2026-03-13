from flask import current_app
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, IntegerField, FileField, SelectField
from wtforms.validators import DataRequired, Length, ValidationError
from utils import FileAllowed, validate_category_and_subcategory, validate_category_and_subcategory, validate_quantity
from models import Category, Subcategory
from forms.validators import validate_no_special_chars
from forms.validators import PriceValidator


class CreateItemForm(FlaskForm):
    """Form for creating or updating an item"""

    item_name = StringField('Item Name', validators=[
        DataRequired(),
        Length(min=1, max=40, message="Item name must be between 1 and 40 characters."),
        validate_no_special_chars],
        filters=[lambda x: x.strip() if x else x])
    description = StringField('Item Description', validators=[
        DataRequired(),
        Length(min=1, max=255, message="Description must be between 1 and 255 characters.")], 
        filters=[lambda x: x.strip() if x else x])
    price = StringField('Price', validators=[DataRequired()],
                        filters=[lambda x: x.strip() if x else x])
    quantity_in_stock = IntegerField('Quantity available', validators=[
        DataRequired(),
        validate_quantity 
    ])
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
    
    submit = SubmitField('Upload Item')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Dynamically configure allowed extensions based on app settings
        allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', ['jpg', 'jpeg', 'png'])
        image_validator = FileAllowed(allowed_extensions, 'Images only!')
        
        # Update the file validators for each image field dynamically
        self.image1.validators[0] = image_validator
        self.image2.validators[0] = image_validator
        self.image3.validators[0] = image_validator
        self.image4.validators[0] = image_validator

    def validate(self, extra_validators=None):
        """Custom validation logic"""

        # Call the original validation method and include extra_validators
        if not super().validate(extra_validators=extra_validators):
            return False

        # Additional custom validation
        if not self.item_name.data and not self.description.data:
            image_fields = [self.image1.data, self.image2.data, self.image3.data, self.image4.data]
            if all(field is None for field in image_fields):
                self.item_name.errors.append("At least one field must be updated.")
                return False
        return True

class EditItemForm(FlaskForm):
    item_name = StringField('Item Name', validators=[
        DataRequired(),
        Length(min=1, max=40, message="Item name must be between 1 and 40 characters."),
        validate_no_special_chars],
        filters=[lambda x: x.strip() if x else x])
    description = StringField('Item Description', validators=[
        DataRequired(),
        Length(min=1, max=255, message="Description must be between 1 and 255 characters.")], 
        filters=[lambda x: x.strip() if x else x])
    category_id = SelectField('Category', choices=[], coerce=int, validators=[DataRequired(), validate_category_and_subcategory])
    subcategory_id = SelectField('Subcategory', choices=[], coerce=int, validators=[DataRequired(), validate_category_and_subcategory])
    price = StringField('Price', validators=[DataRequired(), PriceValidator()],
                        filters=[lambda x: x.strip() if x else x])
    quantity_in_stock = IntegerField('Quantity available', validators=[validate_quantity])

    # Submit button
    submit = SubmitField('Save Changes')

    def __init__(self, *args, **kwargs):
        super(EditItemForm, self).__init__(*args, **kwargs)

        # Populate categories and subcategories dynamically
        self.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
        
        # Only set subcategories if category_id data is present
        if self.category_id.data:
            self.set_subcategories(self.category_id.data)
    
    def set_subcategories(self, category_id):
        """Populates subcategory dropdown based on selected category"""
        subcategories = Subcategory.query.filter_by(category_id=category_id).all()
        self.subcategory_id.choices = [(s.id, s.name) for s in subcategories]

    def populate_from_item(self, item):
        """Populate form with data from existing item"""
        self.item_name.data = item.item_name
        self.category_id.data = item.category_id
        self.subcategory_id.data = item.subcategory_id
        self.description.data = item.description
        self.price.data = item.price
        self.quantity_in_stock.data = item.quantity_in_stock
    
class ImageUploadForm(FlaskForm):
    image1 = FileField('Image 1', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    image2 = FileField('Image 2', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    image3 = FileField('Image 3', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    image4 = FileField('Image 4', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    
    submit = SubmitField('Add Images')

