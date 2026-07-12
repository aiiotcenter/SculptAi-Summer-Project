from flask import Blueprint as bp, Flask, request, make_response,abort
from app.models.iteration import Iteration
from app.models.generation import Generation
from app.db import db

iteartion_bp = bp('iteration',__name__)

@iteartion_bp.route('/api/generation/<int:generation_id>/iterate', methods=['POST'])
def new_iteration(generation_id):
    generation = Generation.query.get(generation_id)
    
    if generation is None:
        abort(404)

    else:
        count = Iteration.query.filter_by(generation_ID=generation_id).count()
        if generation.sculpture_url != None:
            abort(403, "Sculpture has already been designed.")

        elif count>=3:
            abort(403,'Image generation limit reached')

        
        return "placeholder"