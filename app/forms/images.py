
from enum import Enum
from extensions import db
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import Form, FieldList, FormField, StringField, TextAreaField, SelectField, IntegerField, FloatField, URLField, SubmitField
from wtforms.validators import DataRequired, Optional, Length, NumberRange, ValidationError
from datetime import datetime, timezone
from forms.validators import UniqueField, UniqueImageIdField
from models.images import ImageType, StorageLocation, ImageStatus, Image, ImageFileInformation, ImageProperties, ImageItemAssociation, ImageSEOAccessibility, ImageStorageOptimization, ImageAnalyticsManagement, ImageLegalCompliance

class ImageUploadByForm(Form):
    """
    Form for uploading an image and collecting associated metadata.
    """
    # **ImageFileInformation, ImageProperties, ImageItemAssociation, ImageSEOAccessibility, ImageStorageOptimization, ImageAnalyticsManagement, ImageLegalCompliance, ImageContextualMetadata
    image_id = IntegerField(
        'Image ID',
        validators=[
            DataRequired(),
            UniqueField(model=Image, field='image_id', message='Found duplicate Image ID in database.')
        ]
    )
    # **ImageItemAssociation
    item_id = IntegerField(
        'Associated Item ID',
        validators=[DataRequired('Please provide the ID of the item this image is associated with.')],
        description="The ID of the product or entity this image belongs to."
    )
    # **ImageFileInformation
    file_name = StringField(
        validators=[DataRequired()])
    # **None
    image_file = FileField(
        'Image File',
        validators=[
            FileRequired('Please select an image file.'),
            FileAllowed(['jpg', 'png', 'jpeg', 'gif', 'webp'], 'Images only!')
        ]
    )
    # **ImageItemAssociation
    image_type = SelectField(
        'Image Type',
        choices=[(tag.value, tag.name.replace('_', ' ').title()) for tag in ImageType],
        validators=[DataRequired('Please select the type of image.')],
        default=ImageType.PRIMARY.value,
        description="Categorization of the image (e.g., Primary, Thumbnail, Gallery)."
    )

    # Optional 
    sort_order = IntegerField(
        'Sort Order',
        validators=[Optional(), NumberRange(min=0)],
        default=0,
        description="Order in which this image should appear relative to others of the same type for the item."
    )
    # ImageSEOAccessibility
    alt_text = StringField(
        'Alt Text',
        validators=[Optional(), Length(max=255)],
        description="Descriptive text for accessibility and SEO (max 255 characters)."
    )
    description = TextAreaField(
        'Description',
        validators=[Optional()],
        description="Detailed description of the image content."
    )
    keywords = StringField(
        'Keywords',
        validators=[Optional(), Length(max=255)],
        description="Comma-separated keywords for searchability (max 255 characters)."
    )
    # ImageStorageOptimization
    url = URLField(
        'URL',
        validators=[DataRequired()],
        description="If using a CDN, the URL to the image."
    )
    compression_level = IntegerField(
        'Compression Level (0-100)',
        validators=[Optional(), NumberRange(min=0, max=100)],
        description="Desired compression level for the image (0-100, where 100 is no compression)."
    )
    # ImageLegalCompliance
    license = StringField(
        'License',
        validators=[Optional(), Length(max=100)],
        description="Image licensing information (e.g., 'Creative Commons', 'All Rights Reserved')."
    )
    source = StringField(
        'Source',
        validators=[Optional(), Length(max=100)],
        description="Origin or creator of the image."
    )
    usage_restrictions = TextAreaField(
        'Usage Restrictions',
        validators=[Optional()],
        description="Any specific restrictions on the image's use."
    )

class MultiImageUploadForm(FlaskForm):
    """
    Master form to handle uploading multiple images, each with its own metadata.
    """
    # This FieldList will contain multiple instances of ImageUploadByForm
    images = FieldList(
        FormField(ImageUploadByForm),
        min_entries=1,  # Start with at least one image upload section
        # max_entries=5 # Optional: limit the number of images a user can add
    )
    submit = SubmitField('Upload All Images')

