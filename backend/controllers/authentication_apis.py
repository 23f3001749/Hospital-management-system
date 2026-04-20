from flask_restful import Resource
from flask import request,jsonify,make_response
from flask_security import auth_token_required, utils
from controllers.user_datastore import user_datastore
from controllers.database import db
from controllers.models import Patient

class LoginAPI(Resource):
    def post(self):
        cred= request.get_json()
        if not cred:
            return make_response(jsonify({'message': 'No input data provided'}), 400)
        email= cred.get('email')
        password= cred.get('password')
        if not email or not password:
            return make_response(jsonify({'message': 'Email and password are required'}), 400)

        user= user_datastore.find_user(email=email)
        if not user or not utils.verify_password(password, user.password):
            return make_response(jsonify({'message': 'Invalid email or password'}), 401)

        auth_token= user.get_auth_token()
        return make_response(jsonify({'message': 'Login successful','user_details':{'email': user.email,'roles':[role.name for role in user.roles]},'auth_token': auth_token}), 200)


class LogoutAPI(Resource):
    @auth_token_required
    def post(self):
        return make_response(jsonify({'message': 'Logout successful'}), 200)



class RegisterAPI(Resource):
    def post(self):
        data=request.get_json()
        email=data.get('email')
        name=data.get('name')
        password=data.get('password')
        age=data.get('age', 0)
        gender=data.get('gender', '')
        phone=data.get('phone', '')
        if not email or not password:
            return make_response(jsonify({'message': 'Email and password are required'}), 400)
        if '@' not in email or '.' not in email:
            return make_response(jsonify({'message': 'Invalid email format'}), 400)
        if len(password) < 6:
            return make_response(jsonify({'message': 'Password must be at least 6 characters long'}), 400)
        if user_datastore.find_user(email=email):
            return make_response(jsonify({'message': 'User already exists'}), 400)
        user_role=user_datastore.find_role('patient')
        user_datastore.create_user(email=email,password=utils.hash_password(password),roles=[user_role])
        patient= Patient(name=name, age=age, email=email, gender=gender, phone=phone)
        db.session.add(patient)
        db.session.commit()
        return make_response(jsonify({'message': 'User registered successfully', 'user_details': {'email': email, 'roles': ['patient']}}), 201)