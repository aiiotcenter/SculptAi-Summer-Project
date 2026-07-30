from app.db import db

class Iteration(db.Model):
    __tablename__ = "iterations"
    iteration_ID = db.Column(db.Integer, primary_key= True)
    generation_ID = db.Column(db.Integer, db.ForeignKey("generations.generation_ID"))
    image_url = db.Column(db.String(255))
    task_id = db.Column(db.String(255), nullable=True)
    prompt = db.Column(db.String(255))
    iteration_order = db.Column(db.Integer, nullable= False)
