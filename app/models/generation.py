from app.db import db

class Generation(db.Model):
    __tablename__ = "generations"
    generation_ID = db.Column(db.Integer, primary_key= True)
    session_ID = db.Column(db.String(255), db.ForeignKey("sessions.session_ID"))
    sculpture_url = db.Column(db.String(255))
    stl_url = db.Column(db.String(255))
    is_favorite = db.Column(db.Boolean, default = False)
    name = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, server_default = db.func.now())
    source_image_url = db.Column(db.String(255))  # the image that was turned into the sculpture
    sculpted_at = db.Column(db.DateTime)
