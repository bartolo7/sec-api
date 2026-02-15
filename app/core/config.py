import os


class Config:
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
