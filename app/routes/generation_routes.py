from flask import Blueprint as bp, Flask, request, make_response,abort,jsonify
from app.models.generation import Generation
from app.models.session import Session
from app.db import db
from app.models.iteration import Iteration
from app.services.meshy_service import generate_sculpture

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
    "stl_url": generation.stl_url,
    "is_favorite": generation.is_favorite,
    "iterations": iterations_list
}

@generation_bp.route('/api/generation/<int:generation_id>/favorite',methods = ['PATCH'])
def set_favorite(generation_id):

    generation = Generation.query.get(generation_id)

    if generation is None:
        abort(404)
    
    generation.is_favorite = not generation.is_favorite
    
    db.session.commit()
    return {"message": "ok", "is_favorite": generation.is_favorite}

@generation_bp.route('/api/generation/<int:generation_id>',methods=['DELETE'])
def delete_generation(generation_id):
    generation = Generation.query.get(generation_id)

    if generation is None:
        abort(404)

    child_iterations = Iteration.query.filter_by(generation_ID = generation_id).all()
    
    for iteration in child_iterations:
        db.session.delete(iteration)
    db.session.delete(generation)
    db.session.commit()

    return{'message':'Generation deleted'}
    
@generation_bp.route('/api/generation/<int:generation_id>/sculpture', methods=['POST'])
def create_sculpture(generation_id):
    generation = Generation.query.get(generation_id)

    if generation is None:
        abort(404)

    if generation.sculpture_url:
        abort(403)

    data = request.get_json()
    iteration_id = data.get('iteration_id') if data else None

    if not iteration_id:
        abort(400)

    iteration = Iteration.query.get(iteration_id)
    if iteration is None:
        abort(404)

    from app.services.meshy_service import generate_sculpture
    result = generate_sculpture(iteration.image_url)

    generation.sculpture_url = result['sculpture_url']
    generation.stl_url = result['stl_url']
    db.session.commit()

    return {
        "sculpture_url": result['sculpture_url'],
        "stl_url": result['stl_url']
    }