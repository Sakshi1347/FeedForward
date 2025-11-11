
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATABASE_DIR = BASE_DIR / 'database'
DATABASE_DIR.mkdir(exist_ok=True) 

class Config:
    SECRET_KEY = 'your-secret-key-change-this-in-production'
    DEBUG = True
    HOST = '127.0.0.1'
    PORT = 5000
   
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_DIR / "feedback_system.db"}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
