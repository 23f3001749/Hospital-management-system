from flask import request, jsonify, make_response
from flask_security import auth_token_required, roles_required, roles_accepted, current_user
from controllers.models import Doctor, Patient, Department, Appointment, Treatment, DoctorAvailability
from flask_restful import Resource
from controllers.database import db
from controllers.user_datastore import user_datastore
from controllers.cache import cache_response, invalidate_cache
from datetime import date

class AdminAPI(Resource):
    @auth_token_required
    @roles_required('admin')
    @cache_response(timeout=300)
    def get(self):
        total_doctors = Doctor.query.filter_by(is_active=True).count()
        total_patients = Patient.query.count()
        total_appointments = Appointment.query.count()
        today = date.today()
        available_today = db.session.query(DoctorAvailability.doctor_id).filter(
            DoctorAvailability.available_date == today
        ).distinct().count()

        return make_response(jsonify({
            'stats': {
                'totalPatients': total_patients,
                'totalDoctors': total_doctors,
                'availableToday': available_today,
                'totalAppointments': total_appointments
            }
        }), 200)

class AdminAppointmentsAPI(Resource):
    @auth_token_required
    @roles_required('admin')
    def get(self):
        appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
        appointments_list = []
        for apt in appointments:
            appointments_list.append({
                'id': apt.id,
                'patient_name': apt.patient.name if apt.patient else 'Unknown',
                'doctor_name': apt.doctor.name if apt.doctor else 'Unknown',
                'doctor_specialization': apt.doctor.specialization if apt.doctor else '',
                'appointment_date': str(apt.appointment_date),
                'appointment_time': apt.appointment_time,
                'status': apt.status
            })
        return make_response(jsonify({'appointments': appointments_list}), 200)

class AdminDoctorEditAPI(Resource):
    @auth_token_required
    @roles_required('admin')
    def put(self, doctor_id):
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return make_response(jsonify({'message': 'Doctor not found'}), 404)

        data = request.get_json()
        if data.get('name'):
            doctor.name = data['name']
        if data.get('specialization'):
            doctor.specialization = data['specialization']
        if data.get('experience') is not None:
            doctor.experience = data['experience']
        if data.get('department_name'):
            dept = Department.query.filter_by(name=data['department_name']).first()
            if dept:
                doctor.department_name = data['department_name']

        db.session.commit()
        invalidate_cache('/api/admin/stats')
        invalidate_cache('/api/doctors')
        return make_response(jsonify({
            'message': 'Doctor updated successfully',
            'doctor': {
                'id': doctor.id,
                'name': doctor.name,
                'department': doctor.department.name if doctor.department else 'Unknown',
                'specialization': doctor.specialization,
                'experience': doctor.experience
            }
        }), 200)

class PatientAPI(Resource):
    @auth_token_required
    @roles_accepted('admin', 'doctor')
    def get(self):
        patients = Patient.query.all()
        patients_list = []
        for patient in patients:
            patients_list.append({
                'id': patient.id,
                'name': patient.name,
                'age': patient.age,
                'phone': patient.phone or '',
                'email': patient.email,
                'gender': patient.gender or ''
            })
        return make_response(jsonify({'patients': patients_list}), 200)

    @auth_token_required
    @roles_required('admin')
    def delete(self):
        patient_id = request.args.get('id')
        if not patient_id:
            return make_response(jsonify({'message': 'Patient ID is required'}), 400)

        patient = Patient.query.get(patient_id)
        if not patient:
            return make_response(jsonify({'message': 'Patient not found'}), 404)

        # Also delete the associated user
        if patient.user_id:
            user = user_datastore.find_user(id=patient.user_id)
            if user:
                user_datastore.delete_user(user)

        db.session.delete(patient)
        db.session.commit()
        invalidate_cache('/api/admin/stats')
        invalidate_cache('/api/patients')
        return make_response(jsonify({'message': 'Patient deleted successfully'}), 200)

class DoctorBlacklistAPI(Resource):
    @auth_token_required
    @roles_required('admin')
    def put(self, doctor_id):
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return make_response(jsonify({'message': 'Doctor not found'}), 404)

        doctor.is_active = not doctor.is_active
        db.session.commit()
        invalidate_cache('/api/doctors')
        invalidate_cache('/api/available-doctors')
        invalidate_cache('/api/admin/stats')
        status = 'activated' if doctor.is_active else 'blacklisted'
        return make_response(jsonify({
            'message': f'Doctor {status} successfully',
            'doctor': {
                'id': doctor.id,
                'name': doctor.name,
                'is_active': doctor.is_active
            }
        }), 200)