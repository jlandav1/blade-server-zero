# app/config.py
import os
from pathlib import Path
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Base config shared across all environments"""

    # ---- Core Flask ----
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    JSON_SORT_KEYS = False

    # Session Management Config
    SESSION_TYPE = 'filesystem' # Store session on filesystem (default)
    SESSION_PERMANENT = True # Make sure session persists
    SESSION_COOKIE_NAME = 'session_cookie' # Optional: customize session cookie name
    SESSION_COOKIE_SAMESITE = 'Lax' # Ensure cookies are sent with requests in most cases
    SESSION_COOKIE_HTTPONLY = False # Security: Make cookies inaccessible to JavaScript
    SESSION_COOKIE_SECURE = False # Set to True when using HTTPS in production
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)  # Session expiry time

    # Load environment variables for MySQL Database
    SECRET_KEY = os.getenv('SECRETKEY')
    MYSQL_HOST = os.getenv('DBIPADDRESS')
    MYSQL_USER = os.getenv('DBADMIN')
    MYSQL_PASSWORD = os.getenv('MYADMINDBSECRET')
    MYSQL_DB = os.getenv('DBNAME')
    SQLALCHEMY_DATABASE_URI = (
        f"mysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}/{MYSQL_DB}"
    )
    # SQLALCHEMY_DATABASE_URI = f"mysql://{os.getenv('DBADMIN')}:{os.getenv('MYADMINDBSECRET')}@{os.getenv('DBIPADDRESS')}/{os.getenv('DBNAME')}"    
    
    # Load environment variables for object storage
    OCI_CONFIG_PATH = os.getenv("OCIOBJSTORAGECONFIGPATH")
    NAMESPACE = os.getenv("OCINAMESPACE")
    BUCKET_NAME = os.getenv("OBJBUCKETNAME")
    TENANCYHOMEREGION = os.getenv("TENANCYHOMEREGION")
    
    # Define allowed extensions for image upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # Define currency formatting using helpr func in utils for jinja templates
    jinja_env.filters['currency'] = currency_filter
    jinja_env.filters['phone_format'] = phone_format

    # Load environment variables for token generation and email
    app.config['TOKEN_VALIDATION_KEY'] = os.getenv("SECRETKEY")
    app.config['APP_DOMAIN'] = os.getenv("APPDOMAIN")
    app.config['APP_NAME'] = os.getenv("APPNAME")
    app.config['ADMIN_EMAILS'] = os.getenv("ADMINEMAILS")
    app.config['LAST_UPDATE'] = os.getenv("LASTUPDATE")
    app.config['BUSINESS_PHONE'] = os.getenv("BUSINESSPHONE")
    app.config['BUSINESS_ADDRESS'] = os.getenv("BUSINESSADDRESS")
    app.config['BUSINESS_EMAIL'] = os.getenv("BUSINESSEMAIL")
    app.config['BUSINESS_SLOGAN'] = os.getenv("BUSINESSSLOGAN")
    app.config['SMTP_SERVER_HOST'] = os.getenv("SMTPSERVERHOST")
    app.config['SMTP_PORT'] = os.getenv("SMTPPORT")
    app.config['SMTP_SENDER_EMAIL'] = os.getenv("SMTPSENDEREMAIL")
    app.config['SMTP_SENDER_PASSWORD'] = os.getenv("SMTPSENDERPASSWORD")
    
    # Load environment variables for JWT Authn
    app.config['JWT_SECRET_KEY'] = os.getenv('JWTSECRETKEY')
    app.config['JWT_ALGORITHM'] = 'HS256'
    app.config['JWT_COOKIE_NAME'] = 'access_token_cookie'
    app.config['JWT_REFRESH_COOKIE_NAME'] = 'refresh_token_cookie'
    app.config['JWT_TOKEN_LOCATION'] = ["cookies"]
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=7)
    app.config['JWT_BLACKLIST_ENABLED'] = True
    app.config["JWT_COOKIE_SECURE"] = False ## Adjust to True once HTTPS
    app.config['JWT_COOKIE_SAMESITE'] = 'Strict'
    app.config['JWT_COOKIE_CSRF_PROTECT'] = True # Enable CSRF protection
    
    app.config['JWT_HEADER_NAME'] = 'Authorization'
    app.config['JWT_HEADER_TYPE'] = 'Bearer'
    app.config['JWT_IDENTITY_CLAIM'] = 'sub'
    app.config['JWT_CSRF_CHECK_FORM'] = True  # Check CSRF in form data
    app.config['WTF_CSRF_ENABLED'] = False # Enable form signing
    app.config['WTF_CSRF_TIME_LIMIT'] = 3600
    app.config['WTF_CSRF_SECRET_KEY'] = os.getenv('SECRETKEY')
    app.config['WTF_CSRF_HEADERS'] = ['X-CSRFToken', 'X-CSRF-Token']
    app.config['WTF_CSRF_CHECK_DEFAULT'] = True  # Enable CSRF for all routes
    app.config['WTF_CSRF_METHODS'] = ['POST', 'PUT', 'DELETE'] # Methods requiring CSRF


    # Twilio Account SID (username) Auth Token (password)
    app.config['TWILIO_ACCOUNT_SID'] = os.getenv('TWILIOACCOUNTSID')
    app.config['TWILIO_AUTH_TOKEN'] = os.getenv('TWILIOAUTHTOKEN')
    app.config['TWILIO_PHONE_NUMBER'] = os.getenv('TWILIOPHONENUMBER')
    app.config['TWILIO_MESSAGING_SERVICE_SID'] = os.getenv('TWILIOMESSAGINGSERVICESID')

    # Flask Alembic Migrations Diretory
    app.config['FLASK_MIGRATION_DIR'] = os.getenv('MIGRATIONSDIR')

    # ---- Database ----
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # ---- App Settings ----
    APP_NAME = "Corporation Service"
    TIMEZONE = "UTC"

    # ---- Logging ----
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # ---- Pagination / API ----
    DEFAULT_PAGE_SIZE = 50
    MAX_PAGE_SIZE = 200


class DevelopmentConfig(Config):
    DEBUG = True

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'dev.db'}"
    )

    SQLALCHEMY_ECHO = True


class TestingConfig(Config):
    TESTING = True

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "TEST_DATABASE_URL",
        "sqlite:///:memory:"
    )

    SQLALCHEMY_ECHO = False
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    DEBUG = False

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError("DATABASE_URL must be set for production")


# ---- Config Selector ----
ENV = os.getenv("FLASK_ENV", "development").lower()

CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}