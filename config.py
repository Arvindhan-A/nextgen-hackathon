import os


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")

    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASS = os.getenv("SMTP_PASS", "")
    SENDER_NAME = os.getenv("SENDER_NAME", "NextGen Hackathon")

    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
