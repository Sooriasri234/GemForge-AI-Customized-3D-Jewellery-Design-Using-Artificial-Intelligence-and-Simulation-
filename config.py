import os

class Config:
    SECRET_KEY = 'gemforge-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///gemforge.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False