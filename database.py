import os
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- WORKAROUND: Fix bcrypt compatibility issue with newer versions ---
# Newer bcrypt versions (4.1.0+) removed __about__, but passlib still tries to access it
# Patch bcrypt BEFORE passlib imports it, and also patch passlib's internal reference
try:
    import bcrypt
    class MockAbout:
        __version__ = getattr(bcrypt, '__version__', '4.0.0')
    
    if not hasattr(bcrypt, '__about__'):
        bcrypt.__about__ = MockAbout()
    
    # Also patch passlib's internal _bcrypt if it's already imported
    import sys
    if 'passlib.handlers.bcrypt' in sys.modules:
        bcrypt_handler = sys.modules['passlib.handlers.bcrypt']
        if hasattr(bcrypt_handler, '_bcrypt') and not hasattr(bcrypt_handler._bcrypt, '__about__'):
            bcrypt_handler._bcrypt.__about__ = MockAbout()
except (ImportError, AttributeError):
    pass

# --- 1. SETUP DATABASE ---
# Default to SQLite, but allow override via environment variable for production (e.g. PostgreSQL)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./users.db")

# Handle SQLite specific args (Postgres doesn't need check_same_thread)
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- 2. USER MODEL ---
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# --- 3. SECURITY TOOLS ---
# Use bcrypt_sha256 which automatically handles passwords longer than 72 bytes
# by pre-hashing with SHA-256. This also fixes compatibility issues with newer bcrypt versions.
pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    """
    Verify a plain password against a hashed password.
    bcrypt_sha256 automatically handles passwords of any length.
    """
    # Convert to string if needed
    if not isinstance(plain_password, str):
        plain_password = str(plain_password)
    
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """
    Hash a password using bcrypt_sha256.
    bcrypt_sha256 automatically handles passwords of any length by pre-hashing
    with SHA-256, so we don't need to worry about the 72-byte limit.
    """
    # Convert to string if needed
    if not isinstance(password, str):
        password = str(password)
    
    # Validate length (reasonable limits for user experience)
    if len(password) > 200:
        raise ValueError("Password is too long (maximum 200 characters)")
    if len(password) < 3:
        raise ValueError("Password is too short (minimum 3 characters)")
    
    # bcrypt_sha256 handles everything automatically
    return pwd_context.hash(password)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()