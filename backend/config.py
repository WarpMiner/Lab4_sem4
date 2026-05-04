import os
from datetime import timedelta

class Config:
    SECRET_KEY = 'SECRET_KEY'
    SQLALCHEMY_DATABASE_URI = 'postgresql://postgres:postgres@localhost:5433/baggage_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = 'JWT_SECRET_KEY'
    JWT_REFRESH_SECRET_KEY = 'JWT_REFRESH_SECRET_KEY'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=60)  # Короткий access токен
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)     # Длинный refresh токен
    BCRYPT_LOG_ROUNDS = 12
