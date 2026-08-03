import os
from dotenv import load_dotenv

load_dotenv()
from datetime import timedelta

APP_NAME = os.getenv("APP_NAME", "PulseAI Sales")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")
SECRET_KEY = os.getenv("SECRET_KEY", "troque-esta-chave-em-producao")
ACCESS_TOKEN_EXPIRE = timedelta(hours=int(os.getenv("ACCESS_TOKEN_HOURS", "24")))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
