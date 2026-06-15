class Config:
    SECRET_KEY = "tma-secret-key"

    SQLALCHEMY_DATABASE_URI = "sqlite:///tma.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False