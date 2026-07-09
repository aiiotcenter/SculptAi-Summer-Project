from app.db import db

class Session(db.Model):
    __tablename__ = "sessions"
    session_ID = db.Column(db.String(255), primary_key= True)
    created_at = db.Column(db.DateTime, server_default = db.func.now())


