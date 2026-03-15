from datetime import datetime
import pytz
from proj_routes import


def convert_to_utc_from_local_time(local_dt, local_timezone):
    # If the datetime is naive, localize it first
    if local_dt.tzinfo is None:
        local_tz = pytz.timezone(local_timezone)
        local_dt = local_tz.localize(local_dt)
    
    # Convert to UTC
    utc_dt = local_dt.astimezone(pytz.UTC)
    
    return utc_dt

def convert_to_local_from_utc_time(utc_dt, local_timezone):
    # Convert naive datetime to aware datetime in UTC if necessary
    if utc_dt.tzinfo is None:
        utc_dt = utc_dt.replace(tzinfo=pytz.UTC)
    
    # Get the local timezone
    local_tz = pytz.timezone(local_timezone)
    
    # Convert to local time
    local_dt = utc_dt.astimezone(local_tz)
    
    return local_dt

def convert_to_numeric_date(dt):
    """
    Converts a datetime object to a numeric date (seconds since the Unix epoch).
    
    :param dt: A datetime object in UTC timezone
    :return: Numeric date value (seconds since the Unix epoch)
    """
    if dt.tzinfo is None:
        raise ValueError("Datetime object must be timezone-aware.")
    
    # Convert the datetime to a numeric date (float value in seconds)
    return int(dt.timestamp())  # The int() truncates the decimal part, returning an integer

def get_appointment_slot():
    while True:
        try:
            # Collect year
            year = int(input("Enter the year (e.g., 2023): "))
            
            # Collect month
            month = int(input("Enter the month (1-12): "))
            if not 1 <= month <= 12:
                raise ValueError("Month must be between 1 and 12.")

            # Collect day, with basic validation
            day = int(input("Enter the day (1-31): "))
            if not 1 <= day <= 31:
                raise ValueError("Day must be between 1 and 31.")
            
            # Check if the day is valid for the given month and year (simple check)
            if day > (31 if month in [1, 3, 5, 7, 8, 10, 12] else
                      30 if month in [4, 6, 9, 11] else
                      29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28):
                raise ValueError(f"Invalid day for month {month} in year {year}.")

            # Collect hour
            hour = int(input("Enter the hour (0-23): "))
            if not 0 <= hour <= 23:
                raise ValueError("Hour must be between 0 and 23.")

            # Collect minute
            minute = int(input("Enter the minute (0-59): "))
            if not 0 <= minute <= 59:
                raise ValueError("Minute must be between 0 and 59.")

            # Create datetime object
            appointment_slot_LOCAL = datetime(year, month, day, hour, minute)
            return appointment_slot_LOCAL

        except ValueError as e:
            print(f"Invalid input: {e}. Please try again.")

# Scheduling an open slot
scheduler_local_timezone = 'US/Arizona'
appointment_slot_LOCAL = get_appointment_slot()  # Naive local time
appointment_slot_UTC = convert_to_utc_from_local_time(appointment_slot_LOCAL, scheduler_local_timezone)

# Selecting an open slot. Appointment_slot_UTC is already set from above. 
# Convert aware local time to naive local time
# User selects this local time, we need to convert back to UTC for storage
user_local_timezone = 'Europe/Istanbul'
available_appointment_slot_LOCAL = convert_to_local_from_utc_time(appointment_slot_UTC, user_local_timezone)
available_appointment_slot_NAIVE_LOCAL = available_appointment_slot_LOCAL.replace(tzinfo=None)
user_appointment_selection_time_UTC = convert_to_utc_from_local_time(available_appointment_slot_LOCAL, user_local_timezone)

print(f"Local Appointment Slot Time: {appointment_slot_LOCAL}")
print(f"UTC Appointment Slot Time: {appointment_slot_UTC}")
print(f"Appointment Slot in Local Time (Aware): {available_appointment_slot_LOCAL}")
print(f"Appointment Slot in Naive Local Time: {available_appointment_slot_NAIVE_LOCAL}")
print(f"User's Selected Time in UTC: {user_appointment_selection_time_UTC}")

## Output
# Local Appointment Slot Time: 2024-12-25 12:36:00
# UTC Appointment Slot Time: 2024-12-25 19:36:00+00:00
# Appointment Slot in Local Time (Aware): 2024-12-25 22:36:00+03:00
# Appointment Slot in Naive Local Time: 2024-12-25 22:36:00
# User's Selected Time in UTC: 2024-12-25 19:36:00+00:00




# Determine all timezones in pytz for custom config
# all_timezones = pytz.all_timezones
# for timezone in all_timezones:
#     print(timezone)

## -------------- requirements.txt --------------
# pip install Flask-WTF

## -------------- forms/appointment_form.py --------------
# from flask_wtf import FlaskForm
# from wtforms import IntegerField, SubmitField
# from wtforms.validators import DataRequired, NumberRange

# class AppointmentForm(FlaskForm):
#     year = IntegerField('Year', validators=[DataRequired(), NumberRange(min=2023, max=2030, message="Year must be between 2023 and 2030")], default=2023)
#     month = IntegerField('Month', validators=[DataRequired(), NumberRange(min=1, max=12, message="Month must be between 1 and 12")], default=6)
#     day = IntegerField('Day', validators=[DataRequired(), NumberRange(min=1, max=31, message="Day must be between 1 and 31")], default=1)
#     hour = IntegerField('Hour', validators=[DataRequired(), NumberRange(min=0, max=23, message="Hour must be between 0 and 23")], default=10)
#     minute = IntegerField('Minute', validators=[DataRequired(), NumberRange(min=0, max=59, message="Minute must be between 0 and 59")], default=0)
#     submit = SubmitField('Submit Appointment')



## -------------- forms/appointment.html --------------
# <!DOCTYPE html>
# <html lang="en">
# <head>
#     <meta charset="UTF-8">
#     <meta name="viewport" content="width=device-width, initial-scale=1.0">
#     <title>Appointment Time Selection</title>
# </head>
# <body>
#     <h1>Schedule Your Appointment</h1>
#     <form method="POST">
#         {{ form.csrf_access_token }}
#         <p>
#             {{ form.year.label }}<br>
#             {{ form.year(size=4) }}
#         </p>
#         <p>
#             {{ form.month.label }}<br>
#             {{ form.month(size=2) }}
#         </p>
#         <p>
#             {{ form.day.label }}<br>
#             {{ form.day(size=2) }}
#         </p>
#         <p>
#             {{ form.hour.label }}<br>
#             {{ form.hour(size=2) }}
#         </p>
#         <p>
#             {{ form.minute.label }}<br>
#             {{ form.minute(size=2) }}
#         </p>
#         <p>{{ form.submit() }}</p>
#     </form>

#     <script>
#         document.addEventListener('DOMContentLoaded', function() {
#             document.querySelector('form').addEventListener('submit', function(event) {
#                 let year = parseInt(document.getElementById('year').value);
#                 let month = parseInt(document.getElementById('month').value);
#                 let day = parseInt(document.getElementById('day').value);

#                 let daysInMonth = new Date(year, month, 0).getDate(); // Last day of the previous month

#                 if (day > daysInMonth) {
#                     alert('Invalid day for the selected month and year.');
#                     event.preventDefault();
#                 }
#             });
#         });
#     </script>
# </body>
# </html>

# -------------- app.py --------------
# app.config['SECRET_KEY'] = 'your_secret_key_here'

# -------------- blueprints/scheduler.py --------------
# @app.route('/appointment', methods=['GET', 'POST'])
# def appointment():
#     form = AppointmentForm()
#     if form.validate_on_submit():
#         # Process the form data
#         year = form.year.data
#         month = form.month.data
#         day = form.day.data
#         hour = form.hour.data
#         minute = form.minute.data

#         user_appointment_selection_local_time = datetime(year, month, day, hour, minute)
#         local_tz = pytz.timezone('US/Michigan')  # Example timezone
#         local_time_aware = local_tz.localize(user_appointment_selection_local_time)

#         utc_time_for_storage = local_time_aware.astimezone(pytz.UTC)
        
#         print(f"Stored UTC Time: {utc_time_for_storage}")
#         # Here you might return a response or store the time in a database, etc.
#         return f"Appointment set for UTC time: {utc_time_for_storage.isoformat()}"
    
#     return render_template('appointment.html', form=form)