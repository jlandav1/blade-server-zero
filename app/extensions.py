# app/extensions.py
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_wtf.csrf import CSRFProtect
from flask_mysqldb import MySQL
from flask import request
from twilio.rest import Client
from typing import Optional
from twilio.request_validator import RequestValidator

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()
jwt = JWTManager()
mysql = MySQL()


class TwilioClient:
    client: Optional[Client]  # can start as None

    def __init__(self):
        self.client = None
        self.phone_number = None
        self.messaging_service_sid = None

    def init_app(self, app):
        self.client = Client(
            app.config["TWILIO_ACCOUNT_SID"],
            app.config["TWILIO_AUTH_TOKEN"],
        )
        self.phone_number = app.config.get("TWILIO_PHONE_NUMBER")
        self.messaging_service_sid = app.config.get("TWILIO_MESSAGING_SERVICE_SID")

        if not self.messaging_service_sid and not self.phone_number:
            raise ValueError(
                "Twilio config missing: "
                "TWILIO_MESSAGING_SERVICE_SID or TWILIO_PHONE_NUMBER required"
            )

    def send_message(self, body, to):
        # Tell type checker that client is not None
        assert self.client is not None, "Twilio client not initialized!"
        
        if self.messaging_service_sid:
            return self.client.messages.create(
                body=body,
                messaging_service_sid=self.messaging_service_sid,
                to=to,
            )

        return self.client.messages.create(
            body=body,
            from_=self.phone_number,
            to=to,
        )

    def validate_twilio_request(self):
        assert self.client is not None, "Twilio client not initialized!"
        validator = RequestValidator(self.client.auth_token) # type: ignore
        signature = request.headers.get("X-Twilio-Signature", "")
        return validator.validate(request.url, request.form, signature)
    
twilio = TwilioClient()