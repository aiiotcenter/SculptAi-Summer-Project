from flask import Blueprint as bp, Flask, request, make_response,abort
from app.models.generation import Generation
from app.models.session import Session
from app.db import db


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