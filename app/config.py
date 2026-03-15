# app/config.py
import os
from dotenv import load_dotenv
from pathlib import Path
import platform
from datetime import timedelta
from app.paths import BASE_DIR

# # 1. Load the environment variables BEFORE the class is defined
# load_dotenv(dotenv_path='/Users/Shared/STNDVARS/gunicornvars_populated.sh')

# # 2. Load specific secrets (this will NOT overwrite vars already set above)
# load_dotenv(dotenv_path='/Users/Shared/STNDVARS/commonchild.sh')

# 1. Load the environment variables BEFORE the class is defined
load_dotenv(dotenv_path='/Users/Josevv/Desktop/Main/Coding/corp/ignore/VARS/env/gunicorn_corp.env')

# 2. Load specific secrets (this will NOT overwrite vars already set above)
load_dotenv(dotenv_path='/Users/Josevv/Desktop/Main/Coding/corp/ignore/VARS/env/commonchild.env')



class Config:

    """Base config shared across all environments"""

# 1. Determine the driver based on OS

    # Mac (Darwin) uses pymysql to avoid C-extension errors
    if platform.system() == "Darwin":
        DB_DRIVER = "pymysql"
    else:
        # Linux can use the faster mysqldb, but we check if it exists
        try:
            import MySQLdb # type: ignore
            DB_DRIVER = "mysqldb"
        except ImportError:
            DB_DRIVER = "pymysql"

    # ---- Core Flask ----
    SECRET_KEY = os.getenv('SECRETKEY')
    JSON_SORT_KEYS = False

    # Session Management Config
    SESSION_FILE_DIR = BASE_DIR / "sessions" # Store sessions inside the project (not /tmp)
    SESSION_PERMANENT = True # Make sure session persists
    SESSION_COOKIE_NAME = 'session_cookie' # Optional: customize session cookie name
    SESSION_COOKIE_SAMESITE = 'Lax' # Ensure cookies are sent with requests in most cases
    SESSION_COOKIE_HTTPONLY = False # Security: Make cookies inaccessible to JavaScript
    SESSION_COOKIE_SECURE = False # Set to True when using HTTPS in production
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)  # Session expiry time

    # Load environment variables for MySQL Database
    MYSQL_HOST = os.getenv('DBIPADDRESS')
    MYSQL_USER = os.getenv('DBADMIN')
    MYSQL_PASSWORD = os.getenv('MYADMINDBSECRET')
    MYSQL_DB = os.getenv('DBNAME')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---- Database (raw env inputs) ----
    DB_USER = os.getenv("DBSYSADMIN")
    DB_PASSWORD = os.getenv("DBSYSADMINSECRET")
    DB_HOST = os.getenv("DBSYSHOST", "localhost")
    DB_PORT = os.getenv("DBSYSPORT", "3306")
    DB_NAME = os.getenv("DBSYSNAME")
    
    ## Load environment variables for Twilio Messaging
    TWILIO_ACCOUNT_SID = os.getenv('TWILIOACCOUNTSID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIOAUTHTOKEN')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIOPHONENUMBER')
    TWILIO_MESSAGING_SERVICE_SID = os.getenv('TWILIOMESSAGINGSERVICESID')

class DevelopmentConfig(Config):
    DEBUG = True 
    SESSION_COOKIE_SECURE = False
    
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+{Config.DB_DRIVER}://{Config.DB_USER or 'db_admin'}:"
        f"{Config.DB_PASSWORD or 'password'}@{Config.DB_HOST}:"
        f"{Config.DB_PORT}/{Config.DB_NAME or 'mydb_db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True

    SQLALCHEMY_DATABASE_URI = (
            f"mysql+{Config.DB_DRIVER}://{Config.MYSQL_USER}:{Config.MYSQL_PASSWORD}"
            f"@{Config.MYSQL_HOST}/{Config.MYSQL_DB}"
        )

    # Safety check for production
    @classmethod
    def validate(cls):
        if not all([cls.MYSQL_HOST, cls.MYSQL_USER, cls.MYSQL_PASSWORD, cls.MYSQL_DB]):
            raise RuntimeError("Missing required MySQL environment variables for Production")
