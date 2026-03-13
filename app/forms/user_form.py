from flask_wtf import FlaskForm
from wtforms import TextAreaField, IntegerField, StringField, PasswordField, SubmitField, HiddenField, BooleanField
from wtforms.validators import DataRequired, NumberRange, Email, Length, EqualTo, Regexp, InputRequired, Optional
from utils import has_minimum_digits, CustomEmailValidator, PasswordStrengthValidator, ConfirmPasswordValidator


class CreateUserForm(FlaskForm):
     """Form for create user"""
     first_name = StringField('First Name', validators=[
        DataRequired(),
        Length(min=1, max=40),
        Regexp('^[A-Za-z]+$', message='First name must contain only letters.')], 
        filters=[lambda x: x.strip() if x else x])
     last_name = StringField('Last Name', validators=[
        DataRequired(),
        Length(min=1, max=40),
        Regexp('^[A-Za-z]+$', message='Last name must contain only letters.')], 
        filters=[lambda x: x.strip() if x else x])
     email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)], 
                         filters=[lambda x: x.strip().lower() if x else x])
     password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=6),
        PasswordStrengthValidator(message="Password must be at least 6 characters long, include one uppercase letter, and one special character.")
    ])
     password_confirmation = PasswordField('Confirm Password', validators=[
          DataRequired(),
          ConfirmPasswordValidator('password', message="Passwords do not match.")
          ])
     timezone = HiddenField('Timezone')  # Add this field for the timezone
     submit = SubmitField('Register')

class UserLoginForm(FlaskForm):
    """Form for user login"""
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)], 
                        filters=[lambda x: x.strip().lower() if x else x])
    password = PasswordField('Password', validators=[
        DataRequired()
    ])
    submit = SubmitField('Login')

class ForgotPasswordForm (FlaskForm):
     """Form to prcess forgot password function """
     email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)], 
                         filters=[lambda x: x.strip().lower() if x else x])
     submit = SubmitField('Send Reset Link')

class PasswordResetRequestForm (FlaskForm):
     password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=6),
        PasswordStrengthValidator(message="Password must be at least 6 characters long, include one uppercase letter, and one special character.")
    ])
     password_confirmation = PasswordField('Confirm Password', validators=[
          DataRequired(),
          ConfirmPasswordValidator('password', message="Passwords do not match.")
          ])
     submit = SubmitField('Submit')
     #password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
     #password_confirmation = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])

class RenewActivationTokenForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)],
                        filters=[lambda x: x.strip().lower() if x else x])
    submit = SubmitField('Resend Verification Email')

class ContactUsForm(FlaskForm):
    name = StringField('Your Name', validators=[DataRequired()],
                       filters=[lambda x: x.strip() if x else x])
    email = StringField('Your Email', validators=[DataRequired(), Email()],
                        filters=[lambda x: x.strip().lower() if x else x])
    message = TextAreaField('Your Message', validators=[DataRequired()])
    submit = SubmitField('Send Message')

class BasicDetailsForm(FlaskForm):
    first_name = StringField('First Name', validators=[
        Length(min=1, max=40),
        Regexp('^[A-Za-z]+$', message='First name must contain only letters.')],
        filters=[lambda x: x.strip() if x else x])
    last_name = StringField('Last Name', validators=[
        Length(min=1, max=40),
        Regexp('^[A-Za-z]+$', message='Last name must contain only letters.')],
        filters=[lambda x: x.strip() if x else x])
    email = StringField('Primary Email', validators=[
        Email(),
        CustomEmailValidator(),
        Length(max=120)],
        filters=[lambda x: x.strip().lower() if x else x])
    secondary_email = StringField('Secondary Email', validators=[
        Optional(),
        Email(),
        CustomEmailValidator(),
        Length(max=120)],
        filters=[lambda x: x.strip().lower() if x else x])
    phone_number = StringField(
        'Phone Number',
        validators=[
            Optional(),
            Length(min=10, max=15, message='Please enter a valid phone number'),
            has_minimum_digits(10)],
        filters=[lambda x: x.strip() if x else x]
    )
    submit = SubmitField('Update General Details')
    
class PasswordChangeForm(FlaskForm):
    current_password = PasswordField(
        'Current Password',
        validators=[
            DataRequired(),
            Length(min=6, message="Current password must be at least 6 characters long")
        ]
    )
    new_password = PasswordField(
        'New Password',
        validators=[
            DataRequired(),
            Length(min=6, message="New password must be at least 6 characters long")
        ]
    )
    confirm_password = PasswordField(
        'Confirm Password',
        validators=[
            DataRequired(),
            EqualTo('new_password', message="Passwords must match")
        ]
    )
    submit = SubmitField('Update Password')

class HomeAddressForm(FlaskForm):
    street = StringField(
        'Street',
        validators=[DataRequired()],
        filters=[lambda x: x.strip() if x else x]
    )
    secondary_address = StringField(
        'Secondary Address (Apartment, Suite, etc.)',
        validators=[], #Optional Field
        filters=[lambda x: x.strip() if x else x]
    )
    city = StringField(
        'City',
        validators=[DataRequired()],
        filters=[lambda x: x.strip() if x else x]
    )
    state = StringField(
        'State',
        validators=[
            DataRequired(),
            Length(min=2, max=2, message='State must be 2 characters')],
            filters=[lambda x: x.strip() if x else x]
    )
    zip_code = StringField(
        'ZIP Code',
        validators=[
            DataRequired(),
            Length(min=5, max=10, message='ZIP Code must be 5-10 characters')],
            filters=[lambda x: x.strip() if x else x]
    )
    country = StringField(
        'Country',
        validators=[DataRequired()],
        filters=[lambda x: x.strip() if x else x]
    )
    phone_number = StringField(
        'Phone Number',
        validators=[
            DataRequired(),
            Length(min=10, max=15, message='Please enter a valid phone number'),
            has_minimum_digits(10)],
            filters=[lambda x: x.strip() if x else x]
    )
    submit = SubmitField('Save Home Address')

class ShippingAddressForm(FlaskForm):
    same_as_home = BooleanField('Same as Home Address')
    street = StringField(
        'Street',
        validators=[DataRequired()],
        filters=[lambda x: x.strip() if x else x]
    )
    secondary_address = StringField(
        'Secondary Address (Apartment, Suite, etc.)',
        validators=[], # Optional Field
          filters=[lambda x: x.strip() if x else x]
    )
    city = StringField(
        'City',
        validators=[DataRequired()],
        filters=[lambda x: x.strip() if x else x]
    )
    state = StringField(
        'State',
        validators=[
            DataRequired(),
            Length(min=2, max=2, message='State must be 2 characters')],
        filters=[lambda x: x.strip() if x else x]
    )
    zip_code = StringField(
        'ZIP Code',
        validators=[
            DataRequired(),
            Length(min=5, max=10, message='ZIP Code must be 5-10 characters')],
        filters=[lambda x: x.strip() if x else x]
    )
    country = StringField(
        'Country',
        validators=[DataRequired()],
        filters=[lambda x: x.strip() if x else x]
    )
    phone_number = StringField(
        'Phone Number',
        validators=[
            DataRequired(),
            Length(min=10, max=15, message='Please enter a valid phone number'),
            has_minimum_digits(10)],
        filters=[lambda x: x.strip() if x else x]
    )
    submit = SubmitField('Save Shipping Address')

