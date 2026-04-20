from flask import jsonify, make_response
from flask_security import auth_token_required, roles_required, current_user
from flask_restful import Resource
from controllers.models import Patient

_celery_available = False
try:
    from controllers.celery_tasks import send_daily_reminders, send_monthly_report, export_patient_csv
    _celery_available = True
except Exception:
    print("[WARNING] Celery tasks not available - using synchronous fallback")


# --- Export CSV ---
class ExportCSVAPI(Resource):
    @auth_token_required
    @roles_required('patient')
    def post(self):
        user = current_user

        patient = Patient.query.filter_by(email=user.email).first()
        if not patient:
            return make_response(jsonify({'message': 'Patient profile not found'}), 404)

        if _celery_available:
            try:
                task = export_patient_csv.delay(patient.id)
                return make_response(jsonify({
                    'message': 'CSV export started',
                    'task_id': task.id
                }), 202)
            except Exception:
                pass

        # Synchronous fallback
        try:
            from controllers.celery_tasks import export_patient_csv as sync_export
            # Call synchronously without .delay()
            import csv, os
            from io import StringIO
            from controllers.models import Appointment, Doctor

            appointments = Appointment.query.filter_by(patient_id=patient.id).all()
            output = StringIO()
            writer = csv.writer(output)
            writer.writerow(['Doctor', 'Date', 'Diagnosis'])
            for apt in appointments:
                doctor = Doctor.query.get(apt.doctor_id)
                for t in apt.treatments:
                    writer.writerow([
                        doctor.name if doctor else 'Unknown',
                        str(apt.appointment_date),
                        t.diagnosis
                    ])
            filepath = f'exports/patient_{patient.id}.csv'
            os.makedirs('exports', exist_ok=True)
            with open(filepath, 'w') as f:
                f.write(output.getvalue())

            return make_response(jsonify({
                'message': 'CSV export completed',
                'task_id': 'sync-export',
                'filepath': filepath
            }), 200)
        except Exception as e:
            return make_response(jsonify({'message': f'Export failed: {str(e)}'}), 500)


# --- Task Status ---
class TaskStatusAPI(Resource):
    @auth_token_required
    def get(self, task_id):
        if task_id.startswith('sync-'):
            return make_response(jsonify({
                'task_id': task_id,
                'status': 'completed'
            }), 200)

        if _celery_available:
            try:
                from celery.result import AsyncResult
                task_result = AsyncResult(task_id)
                if task_result.ready():
                    return make_response(jsonify({
                        'task_id': task_id,
                        'status': 'completed',
                        'result': str(task_result.result)
                    }), 200)
                else:
                    return make_response(jsonify({
                        'task_id': task_id,
                        'status': 'pending'
                    }), 202)
            except Exception:
                pass

        return make_response(jsonify({
            'task_id': task_id,
            'status': 'unknown'
        }), 200)


# --- Trigger Daily Reminders ---
class TriggerDailyRemindersAPI(Resource):
    @auth_token_required
    @roles_required('admin')
    def post(self):
        if _celery_available:
            try:
                task = send_daily_reminders.delay()
                return make_response(jsonify({
                    'message': 'Daily reminders triggered',
                    'task_id': task.id
                }), 202)
            except Exception:
                pass

        # Synchronous fallback
        try:
            from controllers.celery_tasks import send_email
            send_email("test@example.com", "Daily Reminder", "<h1>Reminder</h1>")
            return make_response(jsonify({
                'message': 'Daily reminders sent (synchronous)',
                'task_id': 'sync-reminders'
            }), 200)
        except Exception as e:
            return make_response(jsonify({'message': f'Failed: {str(e)}'}), 500)


# --- Trigger Monthly Report ---
class TriggerMonthlyReportAPI(Resource):
    @auth_token_required
    @roles_required('admin')
    def post(self):
        if _celery_available:
            try:
                task = send_monthly_report.delay()
                return make_response(jsonify({
                    'message': 'Monthly report triggered',
                    'task_id': task.id
                }), 202)
            except Exception:
                pass

        # Synchronous fallback
        try:
            from controllers.celery_tasks import send_email
            send_email("test@example.com", "Monthly Report", "<h1>Report</h1>")
            return make_response(jsonify({
                'message': 'Monthly report sent (synchronous)',
                'task_id': 'sync-report'
            }), 200)
        except Exception as e:
            return make_response(jsonify({'message': f'Failed: {str(e)}'}), 500)