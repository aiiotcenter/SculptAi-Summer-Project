from app.db import db

class Iteration(db.Model):
    __tablename__ = "iterations"
    iteration_ID = db.Column(db.BigInteger, primary_key= True)
    generation_ID = db.Column(db.BigInteger, db.ForeignKey("generations.generation_ID"))
    image_url = db.Column(db.String(255))
    prompt = db.Column(db.String(255))
    iteration_order = db.Column(db.Integer, nullable= False)
