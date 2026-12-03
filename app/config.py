from dotenv import load_dotenv
load_dotenv()
import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    MESHY_API_KEY = os.environ.get("MESHY_API_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///dev.db")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # Flask rejects bigger uploads with a 413