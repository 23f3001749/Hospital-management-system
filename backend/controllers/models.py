from controllers.database import db
from flask_security import UserMixin, RoleMixin

class User(db.Model, UserMixin):
    id= db.Column(db.Integer, primary_key=True)
    email= db.Column(db.String(255), unique=True)
    password= db.Column(db.String(255))
    active= db.Column(db.Boolean())
    fs_token_uniquifier= db.Column(db.String(255), unique=True, nullable=False)
    fs_uniquifier= db.Column(db.String(255), unique=True, nullable=False)
    roles= db.relationship('Role', secondary='roles_users', backref=db.backref('users', lazy='dynamic'))

class Role(db.Model, RoleMixin):
    id= db.Column(db.Integer(), primary_key=True)
    name= db.Column(db.String(80), unique=True)
    description= db.Column(db.String(255))

roles_users= db.Table('roles_users',
    db.Column('user_id', db.Integer(), db.ForeignKey('user.id')),
    db.Column('role_id', db.Integer(), db.ForeignKey('role.id'))
)

class Department(db.Model):
    id= db.Column(db.Integer, primary_key=True)
    name= db.Column(db.String(80), unique=True)
    description= db.Column(db.String(255))

class Doctor(db.Model):
    id= db.Column(db.Integer(), primary_key=True)
    name= db.Column(db.String(80))
    email= db.Column(db.String(255), unique=True, nullable=False)
    department_name= db.Column(db.String(80), db.ForeignKey('department.name'))
    department= db.relationship('Department', backref=db.backref('doctors', lazy=True))
    experience= db.Column(db.Integer)
    specialization= db.Column(db.String(255))
    is_active= db.Column(db.Boolean(), default=True)
    availabilities = db.relationship('DoctorAvailability', backref=db.backref('doctor', lazy=True), lazy=True)

class Patient(db.Model):
    id= db.Column(db.Integer(), primary_key=True)
    user_id= db.Column(db.Integer(), db.ForeignKey('user.id'))
    name= db.Column(db.String(80))
    email= db.Column(db.String(255), unique=True, nullable=False)
    age= db.Column(db.Integer)
    gender= db.Column(db.String(10))
    phone= db.Column(db.String(20))
    medical_history= db.Column(db.Text)
    user= db.relationship('User', backref=db.backref('patient', uselist=False))


class Appointment(db.Model):
    id= db.Column(db.Integer(), primary_key=True)
    patient_id= db.Column(db.Integer(), db.ForeignKey('patient.id'))
    doctor_id= db.Column(db.Integer(), db.ForeignKey('doctor.id'))
    appointment_date= db.Column(db.Date)
    appointment_time= db.Column(db.String(20))
    status= db.Column(db.String(20), default='scheduled')
    patient= db.relationship('Patient', backref=db.backref('appointments', lazy=True))
    doctor= db.relationship('Doctor', backref=db.backref('appointments', lazy=True))

class DoctorAvailability(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    doctor_id = db.Column(db.Integer(), db.ForeignKey('doctor.id'))
    available_date = db.Column(db.Date, nullable=False)
    slot = db.Column(db.String(30), nullable=False)

class Treatment(db.Model):
    id= db.Column(db.Integer(), primary_key=True)
    appointment_id= db.Column(db.Integer(), db.ForeignKey('appointment.id'))
    subject= db.Column(db.String(80))
    description= db.Column(db.String(255))
    diagnosis= db.Column(db.String(255))
    prescription= db.Column(db.Text)
    notes= db.Column(db.Text)
    treatment_date= db.Column(db.Date)
    appointment= db.relationship('Appointment', backref=db.backref('treatments', lazy=True))