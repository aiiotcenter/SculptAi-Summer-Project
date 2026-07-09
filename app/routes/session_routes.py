from flask import Blueprint as BP, request,make_response
import uuid
from app.models.session import Session
from app.db import db

session_bp = BP('session',__name__)

@session_bp.route('/tester')
def test_function():
    return "Hey"


@session_bp.route('/api/session',methods=['POST'])

def new_sesssion():
    session_id = request.cookies.get('session_id')

    if session_id == None:
        session_id = str(uuid.uuid4())
        new_sesssion = Session(session_ID = session_id)
        db.session.add(new_sesssion)
        db.session.commit()

        response = make_response(session_id)
        response.set_cookie('session_id', session_id)
        return response

    else:
        return session_id

    