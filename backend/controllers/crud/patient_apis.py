from flask import request, jsonify, make_response
from flask_security import auth_token_required, roles_required, current_user
from controllers.models import Patient, Doctor, Department, Appointment, Treatment, DoctorAvailability
from flask_restful import Resource
from controllers.database import db
from controllers.user_datastore import user_datastore
from controllers.cache import cache_response, invalidate_cache
from datetime import datetime, date


class PatientDashboardAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    def get(self):
        user = current_user

        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        patient = Patient.query.filter_by(email=user.email).first()
        patient_name = patient.name if patient and patient.name else user.email.split('@')[0]

        # Get upcoming and past appointments
        today = date.today()
        all_appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()

        upcoming = []
        past = []
        for apt in all_appointments:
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
                'doctor_name': apt.doctor.name if apt.doctor else 'Unknown',
                'doctor_specialization': apt.doctor.specialization if apt.doctor else '',
                'date': str(apt.appointment_date),
                'time': apt.appointment_time,
                'status': apt.status,
                'treatments': treatments
            }

            if apt.appointment_date >= today and apt.status == 'scheduled':
                upcoming.append(apt_data)
            else:
                past.append(apt_data)

        return make_response(jsonify({
            'patient_details': {
                'id': patient.id,
                'email': user.email,
                'name': patient_name,
                'age': patient.age,
                'gender': patient.gender,
                'phone': patient.phone,
                'medical_history': patient.medical_history
            },
            'upcoming_appointments': upcoming,
            'past_appointments': past
        }), 200)

class PatientProfileAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    def put(self):
        user = current_user
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        patient = Patient.query.filter_by(email=user.email).first()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        data = request.get_json() or {}
        if 'name' in data:
            patient.name = data['name']
        if 'age' in data:
            patient.age = data['age']
        if 'gender' in data:
            patient.gender = data['gender']
        if 'phone' in data:
            patient.phone = data['phone']
        if 'medical_history' in data:
            patient.medical_history = data['medical_history']

        db.session.commit()
        invalidate_cache('/api/patient/dashboard')

        return make_response(jsonify({
            'message': 'Profile updated successfully',
            'patient': {
                'id': patient.id,
                'name': patient.name,
                'email': patient.email,
                'age': patient.age,
                'gender': patient.gender,
                'phone': patient.phone,
                'medical_history': patient.medical_history
            }
        }), 200)

class DepartmentsAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    @cache_response(timeout=300)
    def get(self):
        departments = Department.query.all()
        departments_list = []
        for dept in departments:
            doctor_count = Doctor.query.filter_by(department_name=dept.name, is_active=True).count()
            departments_list.append({
                'id': dept.id,
                'name': dept.name,
                'description': dept.description,
                'doctor_count': doctor_count
            })
        return make_response(jsonify({'departments': departments_list}), 200)

class AvailableDoctorsAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    @cache_response(timeout=120)
    def get(self):
        department_name = request.args.get('department')
        if not department_name:
            return make_response(jsonify({'message': 'Department is required'}), 400)

        doctors = Doctor.query.filter_by(department_name=department_name, is_active=True).all()
        doctors_list = []
        for doctor in doctors:
            # Get availability for next 7 days
            today = date.today()
            availabilities = DoctorAvailability.query.filter(
                DoctorAvailability.doctor_id == doctor.id,
                DoctorAvailability.available_date >= today
            ).all()

            avail_list = []
            for avail in availabilities:
                avail_list.append({
                    'date': str(avail.available_date),
                    'slot': avail.slot
                })

            doctors_list.append({
                'id': doctor.id,
                'name': doctor.name,
                'specialization': doctor.specialization,
                'experience': doctor.experience,
                'availability': avail_list
            })
        return make_response(jsonify({'doctors': doctors_list}), 200)

class TimeSlotsAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    def get(self):
        possible_slots = ['Morning', 'Evening']

        doctor_id = request.args.get('doctor_id', type=int)
        appointment_date_str = request.args.get('appointment_date')
        appointment_date = None

        if doctor_id and appointment_date_str:
            try:
                appointment_date = date.fromisoformat(appointment_date_str)
            except ValueError:
                return make_response(jsonify({'message': 'Invalid appointment_date format'}), 400)

        if doctor_id and appointment_date:
            # Get doctor's available slots for this date
            available_slots = set()
            availabilities = DoctorAvailability.query.filter_by(
                doctor_id=doctor_id,
                available_date=appointment_date
            ).all()
            for avail in availabilities:
                if avail.slot == 'morning':
                    available_slots.add('Morning')
                elif avail.slot == 'evening':
                    available_slots.add('Evening')

            # Exclude already booked slots
            booked_slots = set()
            appointments = Appointment.query.filter_by(
                doctor_id=doctor_id,
                appointment_date=appointment_date
            ).filter(Appointment.status != 'cancelled').all()
            for apt in appointments:
                if apt.appointment_time:
                    booked_slots.add(apt.appointment_time)

            time_slots = [slot for slot in possible_slots if slot in available_slots and slot not in booked_slots]
        else:
            time_slots = possible_slots

        return make_response(jsonify({'time_slots': time_slots}), 200)

class AppointmentAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    def post(self):
        user = current_user

        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        patient = Patient.query.filter_by(email=user.email).first()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        data = request.get_json()
        doctor_id = data.get('doctor_id')
        appointment_date_str = data.get('appointment_date')
        appointment_time = data.get('appointment_time')

        if not doctor_id or not appointment_date_str or not appointment_time:
            return make_response(jsonify({'message': 'All fields are required'}), 400)

        try:
            appointment_date = date.fromisoformat(appointment_date_str)
        except ValueError:
            return make_response(jsonify({'message': 'Invalid appointment_date format'}), 400)

        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return make_response(jsonify({'message': 'Doctor not found'}), 404)

        if not doctor.is_active:
            return make_response(jsonify({'message': 'This doctor is not available for appointments'}), 400)

        # Prevent booking in the past
        if appointment_date < date.today():
            return make_response(jsonify({'message': 'Cannot book appointments in the past'}), 400)

        existing_appointment = Appointment.query.filter_by(
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time
        ).filter(Appointment.status != 'cancelled').first()
        if existing_appointment:
            return make_response(jsonify({'message': 'This time slot is already booked for the selected doctor and date'}), 400)

        # Also check patient doesn't have double booking
        patient_double = Appointment.query.filter_by(
            patient_id=patient.id,
            appointment_date=appointment_date,
            appointment_time=appointment_time
        ).filter(Appointment.status != 'cancelled').first()
        if patient_double:
            return make_response(jsonify({'message': 'You already have an appointment at this time'}), 400)

        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status='scheduled'
        )
        db.session.add(appointment)
        db.session.commit()
        invalidate_cache('/api/patient/dashboard')
        invalidate_cache('/api/available-doctors')
        invalidate_cache('/api/admin/stats')
        invalidate_cache('/api/doctor/dashboard')

        return make_response(jsonify({
            'message': 'Appointment booked successfully',
            'appointment': {
                'id': appointment.id,
                'doctor': doctor.name,
                'date': str(appointment_date),
                'time': appointment_time
            }
        }), 201)

    @auth_token_required
    @roles_required('patient')
    def get(self):
        user = current_user

        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        patient = Patient.query.filter_by(email=user.email).first()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(Appointment.appointment_date.desc()).all()
        appointments_list = []
        for apt in appointments:
            treatments = []
            if apt.treatments:
                for treatment in apt.treatments:
                    treatments.append({
                        'id': treatment.id,
                        'diagnosis': treatment.diagnosis,
                        'prescription': treatment.prescription,
                        'notes': treatment.notes,
                        'subject': treatment.subject,
                        'description': treatment.description,
                        'date': str(treatment.treatment_date) if treatment.treatment_date else None
                    })

            appointments_list.append({
                'id': apt.id,
                'doctor_name': apt.doctor.name if apt.doctor else 'Unknown',
                'doctor_specialization': apt.doctor.specialization if apt.doctor else '',
                'date': str(apt.appointment_date),
                'time': apt.appointment_time,
                'status': apt.status,
                'treatments': treatments
            })

        return make_response(jsonify({'appointments': appointments_list}), 200)


class AppointmentCancelAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    def put(self, appointment_id):
        user = current_user
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        patient = Patient.query.filter_by(email=user.email).first()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        if appointment.patient_id != patient.id:
            return make_response(jsonify({'message': 'Unauthorized for this appointment'}), 403)

        if appointment.status == 'cancelled':
            return make_response(jsonify({'message': 'Appointment is already cancelled'}), 400)

        if appointment.status == 'completed':
            return make_response(jsonify({'message': 'Cannot cancel a completed appointment'}), 400)

        appointment.status = 'cancelled'
        db.session.commit()
        invalidate_cache('/api/patient/dashboard')
        invalidate_cache('/api/admin/stats')
        invalidate_cache('/api/doctor/dashboard')

        return make_response(jsonify({
            'message': 'Appointment cancelled successfully',
            'appointment': {
                'id': appointment.id,
                'status': appointment.status
            }
        }), 200)


class AppointmentNoteAPI(Resource):
    @auth_token_required
    @roles_required('doctor')
    def post(self, appointment_id):
        user = current_user
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)

        doctor = Doctor.query.filter_by(email=user.email).first()
        if not doctor:
            return make_response(jsonify({'message': 'Doctor profile not found'}), 404)

        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return make_response(jsonify({'message': 'Appointment not found'}), 404)

        if appointment.doctor_id != doctor.id:
            return make_response(jsonify({'message': 'Unauthorized for this appointment'}), 403)

        data = request.get_json() or {}
        subject = data.get('subject')
        description = data.get('description')
        diagnosis = data.get('diagnosis', subject or '')
        prescription = data.get('prescription', '')
        notes = data.get('notes', description or '')

        if not diagnosis:
            return make_response(jsonify({'message': 'Diagnosis is required'}), 400)

        treatment = Treatment(
            appointment_id=appointment.id,
            subject=subject or diagnosis,
            description=description or notes,
            diagnosis=diagnosis,
            prescription=prescription,
            notes=notes,
            treatment_date=date.today()
        )
        appointment.status = 'completed'
        db.session.add(treatment)
        db.session.commit()
        invalidate_cache('/api/patient/dashboard')
        invalidate_cache('/api/doctor/dashboard')
        invalidate_cache('/api/admin/stats')

        return make_response(jsonify({
            'message': 'Treatment note saved successfully',
            'treatment': {
                'id': treatment.id,
                'subject': treatment.subject,
                'diagnosis': treatment.diagnosis,
                'prescription': treatment.prescription,
                'notes': treatment.notes,
                'date': str(treatment.treatment_date)
            }
        }), 201)