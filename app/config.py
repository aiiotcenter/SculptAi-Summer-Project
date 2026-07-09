from dotenv import load_dotenv
load_dotenv()
import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
    MESHY_API_KEY = os.environ.get("MESHY_API_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///dev.db")
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "gemini")