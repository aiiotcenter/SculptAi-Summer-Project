from flask import Blueprint as BP,jsonify,render_template, abort,request,make_response
import uuid
from app.models.session import Session
from app.db import db
from app.models.generation import Generation


session_bp = BP('session',__name__)

@session_bp.route('/')
def index():
    return render_template('index.html')


@session_bp.route('/api/session',methods=['POST'])

def new_session():
    
    session_id = request.cookies.get('session_id')

    if session_id == None:
        session_id = str(uuid.uuid4())
        new_sesssion = Session(session_ID = session_id)
        db.session.add(new_sesssion)
        db.session.commit()

        response = make_response(session_id)
        response.set_cookie('session_id', session_id,max_age=60*60*24*30, httponly=True)
        return response

    else:
        return session_id


@session_bp.route('/api/session/generations', methods=['GET'])
def get_generations():

    session_id = request.cookies.get('session_id')
    if session_id == None:
        abort(400)
    all_generations = Generation.query.filter_by(session_ID=session_id).all()
    generations_list = [
        {
            "generation_id": i.generation_ID,
            "name": i.name,
            "is_favorite": i.is_favorite,
            "created_at": i.created_at
        }
        for i in all_generations
    ]

    return jsonify(generations_list)
