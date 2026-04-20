from flask import Flask
from flask_security import Security

from controllers.database import db
from controllers.config import Config
from controllers.user_datastore import user_datastore
from flask_restful import Api
from controllers.authentication_apis import LoginAPI, LogoutAPI, RegisterAPI
from controllers.crud.doctor_apis import DoctorAPI, DoctorDashboardAPI, DoctorAvailabilityAPI, AppointmentStatusAPI
from controllers.models import Department
from flask_cors import CORS
from controllers.crud.admin_apis import AdminAPI, PatientAPI, AdminAppointmentsAPI, AdminDoctorEditAPI, DoctorBlacklistAPI
from controllers.crud.patient_apis import PatientDashboardAPI, PatientProfileAPI, DepartmentsAPI, AvailableDoctorsAPI, TimeSlotsAPI, AppointmentAPI, AppointmentCancelAPI, AppointmentNoteAPI
from controllers.crud.task_apis import ExportCSVAPI, TaskStatusAPI, TriggerDailyRemindersAPI, TriggerMonthlyReportAPI
from sqlalchemy import text


def start_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config['CORS_HEADERS'] = 'Content-Type,Authentication-token,Authorization'
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True, allow_headers=['Content-Type','Authentication-token','Authorization'])
    db.init_app(app)
    security = Security(app, user_datastore)
    api = Api(app)

    # Try to initialize Celery (optional - won't crash if Redis is down)
    celery = None
    try:
        from controllers.celery_tasks import init_celery
        celery = init_celery(app)
    except Exception:
        print("[WARNING] Celery not available - async tasks will run synchronously")

    with app.app_context():
        db.create_all()
        admin_role = user_datastore.find_or_create_role(name='admin', description='Administrator')
        doctor_role = user_datastore.find_or_create_role(name='doctor', description='Doctor')
        patient_role = user_datastore.find_or_create_role(name='patient', description='Patient')
        if not user_datastore.find_user(email='admin@example.com'):
            user_datastore.create_user(
                email='admin@example.com',
                password='password',
                roles=[admin_role]
            )

        for name, desc in [("Cardiology", "Heart related treatments"),
                           ("Neurology", "Brain and nervous system treatments"),
                           ("Orthopedics", "Bone and joint treatments"),
                           ("Pediatrics", "Child healthcare")]:
            if not Department.query.filter_by(name=name).first():
                db.session.add(Department(name=name, description=desc))
        db.session.commit()

    return app, api, celery


app, api, celery = start_app()

# Auth
api.add_resource(LoginAPI, '/api/login')
api.add_resource(LogoutAPI, '/api/logout')
api.add_resource(RegisterAPI, '/api/register')

# Doctor
api.add_resource(DoctorAPI, '/api/doctors')
api.add_resource(DoctorDashboardAPI, '/api/doctor/dashboard')
api.add_resource(DoctorAvailabilityAPI, '/api/doctor/availability')
api.add_resource(AppointmentStatusAPI, '/api/appointments/<int:appointment_id>/status')

# Admin
api.add_resource(AdminAPI, '/api/admin/stats')
api.add_resource(AdminAppointmentsAPI, '/api/admin/appointments')
api.add_resource(AdminDoctorEditAPI, '/api/doctors/<int:doctor_id>/edit')
api.add_resource(DoctorBlacklistAPI, '/api/doctors/<int:doctor_id>/blacklist')
api.add_resource(PatientAPI, '/api/patients')

# Patient
api.add_resource(PatientDashboardAPI, '/api/patient/dashboard')
api.add_resource(PatientProfileAPI, '/api/patient/profile')
api.add_resource(DepartmentsAPI, '/api/departments')
api.add_resource(AvailableDoctorsAPI, '/api/available-doctors')
api.add_resource(TimeSlotsAPI, '/api/time-slots')
api.add_resource(AppointmentAPI, '/api/appointments')
api.add_resource(AppointmentCancelAPI, '/api/appointments/<int:appointment_id>/cancel')
api.add_resource(AppointmentNoteAPI, '/api/appointments/<int:appointment_id>/notes')

# Celery task triggers
api.add_resource(ExportCSVAPI, '/api/patient/export-csv')
api.add_resource(TaskStatusAPI, '/api/task-status/<string:task_id>')
api.add_resource(TriggerDailyRemindersAPI, '/api/admin/trigger-reminders')
api.add_resource(TriggerMonthlyReportAPI, '/api/admin/trigger-report')

if __name__ == '__main__':
    app.run(debug=True)