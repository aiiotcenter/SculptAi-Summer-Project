from flask import Blueprint as BP

session_bp = BP('session',__name__)

@session_bp.route('/tester')
def test_function():
    return "Hey"


@session_bp.route('/api/session',methods=['POST'])
def new_sesssion():
    return 'idk'