from flask import Blueprint as bp, Flask, request, make_response,abort, json
from app.models.iteration import Iteration
from app.models.generation import Generation
from app.db import db
from app.services.gemini_service import generate_image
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

        
        data = request.get_json()
        prompt = data.get('prompt')
    
        if prompt == None:
            abort(400)
        
        else:
            image_path = generate_image(prompt)
            count += 1

            if count == 1:
                generation.name = prompt[:50]
            new_iteration = Iteration(
                    generation_ID = generation_id,
                    image_url = image_path,
                    prompt = prompt,
                    iteration_order = count
                )

            db.session.add(new_iteration)
            db.session.commit()

            return {"iteration_id": new_iteration.iteration_ID, "image_url": image_path}
            