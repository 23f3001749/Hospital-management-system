from flask_restful import Resource
from flask import request,jsonify,make_response
from flask_security import utils,auth_token_required,roles_required,roles_accepted,current_user
from controllers.user_datastore import user_datastore
from controllers.database import db
from controllers.models import Doctor, Department, Patient, Appointment, DoctorAvailability, Treatment
from controllers.cache import cache_response, invalidate_cache
from datetime import date


class DoctorAPI(Resource):
    @auth_token_required
    @roles_required('admin')
    @cache_response(timeout=120)
    def get(self):
        doctors = Doctor.query.all()
        doctors_list = []
        for doctor in doctors:
            doctors_list.append({
                'id': doctor.id,
                'name': doctor.name,
                'department': doctor.department.name if doctor.department else 'Unknown',
                'experience': doctor.experience,
                'specialization': doctor.specialization,
                'email': doctor.email,
                'is_active': doctor.is_active
            })
        return make_response(jsonify({'doctors': doctors_list}), 200)

    @auth_token_required
    @roles_required('admin')
    def post(self):
        data= request.get_json()
        name= data.get('name')
        department_name= data.get('department_name')
        experience= data.get('experience')
        specialization= data.get('specialization')
        email= data.get('email')
        password= data.get('password')

        if not name or not department_name or experience is None or not specialization or not email or not password:
            return make_response(jsonify({'message': 'All fields are required'}), 400)

        department= Department.query.filter_by(name=department_name).first()
        if not department:
            return make_response(jsonify({'message': 'Department not found'}), 404)

        # Check if email already exists
        if user_datastore.find_user(email=email):
            return make_response(jsonify({'message': 'A user with this email already exists'}), 400)

        doctor= Doctor(name=name, email=email, department_name=department.name, experience=experience, specialization=specialization)
        doctor_role = user_datastore.find_role('doctor')
        user_datastore.create_user(email=email, password=utils.hash_password(password), roles=[doctor_role])
        db.session.add(doctor)
        db.session.commit()
        invalidate_cache('/api/doctors')
        invalidate_cache('/api/admin/stats')
        return make_response(jsonify({'message': 'Doctor created successfully', 'doctor': {'id': doctor.id, 'name': doctor.name, 'department': department.name, 'experience': doctor.experience, 'specialization': doctor.specialization,'email': doctor.email}}), 201)

    @auth_token_required
    @roles_required('admin')
    def delete(self):
        doctor_id = request.args.get('id')
        if not doctor_id:
            return make_response(jsonify({'message': 'Doctor ID is required'}), 400)

        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return make_response(jsonify({'message': 'Doctor not found'}), 404)

        # Also delete the associated user
        user = user_datastore.find_user(email=doctor.email)
        if user:
            user_datastore.delete_user(user)

        db.session.delete(doctor)
        db.session.commit()
        invalidate_cache('/api/doctors')
        invalidate_cache('/api/admin/stats')
        return make_response(jsonify({'message': 'Doctor deleted successfully'}), 200)



class DoctorDashboardAPI(Resource):
    @auth_token_required
    @roles_required('doctor')
    def get(self):
        user = current_user

        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        doctor = Doctor.query.filter_by(email=user.email).first()

        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        today = date.today()

        # Get all appointments for this doctor
        appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()

        # Separate today, upcoming, and past appointments
        today_appointments = []
        past_appointments = []
        upcoming_appointments = []
        for apt in appointments:
            # Get treatments for this appointment
            treatments = []
            for t in apt.treatments:
                treatments.append({
                    'id': t.id,
                    'diagnosis': t.diagnosis,
                    'prescription': t.prescription,
                    'notes': t.notes,
                    'date': str(t.treatment_date) if t.treatment_date else None
                })

            apt_data = {
                'id': apt.id,
                'patient_name': apt.patient.name if apt.patient else 'Unknown',
                'patient_age': apt.patient.age if apt.patient else None,
                'patient_gender': apt.patient.gender if apt.patient else 'Unknown',
                'patient_id': apt.patient.id if apt.patient else None,
                'appointment_time': apt.appointment_time,
                'appointment_date': str(apt.appointment_date),
                'status': apt.status,
                'treatments': treatments
            }
            if apt.appointment_date == today:
                today_appointments.append(apt_data)
            elif apt.appointment_date > today and apt.status == 'scheduled':
                upcoming_appointments.append(apt_data)
            else:
                past_appointments.append(apt_data)

        # Get doctor availability
        availabilities = DoctorAvailability.query.filter_by(doctor_id=doctor.id).all()
        availability_list = []
        for avail in availabilities:
            availability_list.append({
                'id': avail.id,
                'available_date': str(avail.available_date),
                'slot': avail.slot
            })

        # Stats - count distinct patient IDs manually for SQLite compatibility
        patient_ids = set()
        for apt in appointments:
            if apt.patient_id:
                patient_ids.add(apt.patient_id)
        total_patients = len(patient_ids)
        total_appointments = len(appointments)

        return make_response(jsonify({
            'doctor': {
                'id': doctor.id,
                'name': doctor.name,
                'email': doctor.email,
                'specialization': doctor.specialization,
                'experience': doctor.experience,
                'department': doctor.department.name if doctor.department else 'Unknown'
            },
            'today_appointments': today_appointments,
            'past_appointments': past_appointments,
            'upcoming_appointments': upcoming_appointments,
            'availability': availability_list,
            'stats': {
                'todayCount': len(today_appointments),
                'totalPatients': total_patients,
                'totalAppointments': total_appointments
            }
        }), 200)

class DoctorAvailabilityAPI(Resource):
    @auth_token_required
    @roles_required('doctor')
    def post(self):
        user = current_user
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        doctor = Doctor.query.filter_by(email=user.email).first()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        data = request.get_json() or {}
        selected_date = data.get('date')
        slot = data.get('slot')

        if not selected_date or not slot:
            return make_response(jsonify({'message': 'Date and slot are required'}), 400)

        try:
            chosen_date = date.fromisoformat(selected_date)
        except ValueError:
            return make_response(jsonify({'message': 'Invalid date format'}), 400)

        if chosen_date < date.today():
            return make_response(jsonify({'message': 'Cannot add a date before today'}), 400)

        if slot not in ['morning', 'evening']:
            return make_response(jsonify({'message': 'Invalid slot'}), 400)

        existing = DoctorAvailability.query.filter_by(doctor_id=doctor.id, available_date=chosen_date, slot=slot).first()
        if existing:
            return make_response(jsonify({
                'message': 'Availability already exists',
                'availability': {
                    'id': existing.id,
                    'date': str(existing.available_date),
                    'slot': existing.slot
                }
            }), 200)

        availability = DoctorAvailability(
            doctor_id=doctor.id,
            available_date=chosen_date,
            slot=slot
        )
        db.session.add(availability)
        db.session.commit()
        invalidate_cache('/api/available-doctors')

        return make_response(jsonify({
            'message': 'Availability saved successfully',
            'availability': {
                'id': availability.id,
                'date': str(availability.available_date),
                'slot': availability.slot
            }
        }), 201)

class AppointmentStatusAPI(Resource):
    @auth_token_required
    @roles_accepted('doctor', 'patient')
    def put(self, appointment_id):
        user = current_user
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        data = request.get_json() or {}
        new_status = data.get('status')

        if new_status not in ['completed', 'cancelled']:
            return make_response(jsonify({'message': 'Status must be completed or cancelled'}), 400)

        # Check authorization
        user_roles = [role.name for role in user.roles]

        if 'doctor' in user_roles:
            doctor = Doctor.query.filter_by(email=user.email).first()
            if not doctor or appointment.doctor_id != doctor.id:
                return make_response(jsonify({'message': 'Unauthorized for this appointment'}), 403)
        elif 'patient' in user_roles:
            patient = Patient.query.filter_by(email=user.email).first()
            if not patient or appointment.patient_id != patient.id:
                return make_response(jsonify({'message': 'Unauthorized for this appointment'}), 403)
        else:
            return make_response(jsonify({'message': 'Unauthorized'}), 403)

        # Patient can only cancel, not complete
        if 'patient' in user_roles and new_status == 'completed':
            return make_response(jsonify({'message': 'Patients cannot mark appointments as completed'}), 403)

        appointment.status = new_status
        db.session.commit()
        invalidate_cache('/api/patient/dashboard')
        invalidate_cache('/api/doctor/dashboard')

        return make_response(jsonify({
            'message': f'Appointment marked as {new_status}',
            'appointment': {
                'id': appointment.id,
                'status': appointment.status
            }
        }), 200)