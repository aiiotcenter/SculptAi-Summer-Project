from flask import Blueprint as bp, Flask, request, make_response,abort,jsonify
from app.models.generation import Generation
from app.models.session import Session
from app.db import db
from app.models.iteration import Iteration
from app.services.meshy_service import generate_sculpture, get_uploads_dir
import os
import uuid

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
    "source_image_url": generation.source_image_url,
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

    return save_sculpture(generation, iteration.image_url)


@generation_bp.route('/api/generation/<int:generation_id>/upload', methods=['POST'])
def upload_image(generation_id):
    """User's own PNG/JPG skips image generation and goes straight to 3D."""
    generation = Generation.query.get(generation_id)

    if generation is None:
        abort(404)

    if generation.sculpture_url or Iteration.query.filter_by(generation_ID=generation_id).count():
        return {"error": "Images can only be uploaded to a new, empty sculpture."}, 409

    file = request.files.get('image')
    if file is None or not file.filename:
        return {"error": "No image was sent."}, 400

    original_name, extension = os.path.splitext(file.filename)
    extension = extension.lower()
    if extension not in ('.png', '.jpg', '.jpeg'):
        return {"error": "Only PNG and JPG images are allowed."}, 400

    # Never use the user's file name on disk: names like "../../app/config.py" could overwrite files.
    path = os.path.join(get_uploads_dir(), f"{uuid.uuid4()}{extension}")
    file.save(path)

    generation.name = original_name[:50]
    return save_sculpture(generation, path)


def save_sculpture(generation, image_path):
    """Shared by both routes: run image-to-3D and record the result on the generation."""
    result = generate_sculpture(image_path)

    generation.source_image_url = image_path
    generation.sculpture_url = result['sculpture_url']
    generation.stl_url = result['stl_url']
    generation.sculpted_at = db.func.now()
    db.session.commit()

    return {
        "sculpture_url": result['sculpture_url'],
        "stl_url": result['stl_url'],
        "source_image_url": image_path
    }