from flask import Blueprint as bp, Flask, request, make_response,abort,jsonify
from app.models.generation import Generation
from app.models.session import Session
from app.db import db
from app.models.iteration import Iteration

generation_bp = bp('generation',__name__)

@generation_bp.route('/api/generation',methods=['POST'])
def new_generation():

    session_id = request.cookies.get('session_id')
    
    if session_id == None:
        abort(400)       
    
    else:
        new_generation = Generation(session_ID = session_id)
        db.session.add(new_generation)
        db.session.commit()

        return str(new_generation.generation_ID)
    

@generation_bp.route('/api/generation/<int:generation_id>', methods=['GET'])
def generations(generation_id):
    generation = Generation.query.get(generation_id)
    
    if generation is None:
        abort(404)
    
    iterations = Iteration.query.filter_by(generation_ID = generation_id).all()
    iterations_list = [
        {
            "iteration_id": i.iteration_ID,
            "image_url": i.image_url,
            "prompt": i.prompt,
            "iteration_order": i.iteration_order
        }
        for i in iterations
    ]

    return {
    "generation_id": generation.generation_ID,
    "name": generation.name,
    "sculpture_url": generation.sculpture_url,
    "is_favorite": generation.is_favorite,
    "iterations": iterations_list
}