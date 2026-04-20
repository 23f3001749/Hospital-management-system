from celery import Celery
from celery.schedules import crontab
import csv
import os
from datetime import date, timedelta
from io import StringIO
import smtplib
from email.mime.text import MIMEText

# Single global Celery instance
celery = Celery("app")


# Initialize Celery config
def init_celery(app):
    celery.conf.update(
        broker_url=app.config.get('broker_url', 'redis://localhost:6379/1'),
        result_backend=app.config.get('result_backend', 'redis://localhost:6379/2'),
    )

    # 🔥 For testing (runs frequently)
    celery.conf.beat_schedule = {
        'daily-reminders': {
            'task': 'controllers.celery_tasks.send_daily_reminders',
            'schedule': 10.0,  # every 10 sec
        },
        'monthly-report': {
            'task': 'controllers.celery_tasks.send_monthly_report',
            'schedule': 30.0,
        },
    }

    return celery


# MailHog SMTP helper
def send_email(to_email, subject, body):
    msg = MIMEText(body, "html")
    msg["Subject"] = subject
    msg["From"] = "hospital@example.com"
    msg["To"] = to_email

    try:
        with smtplib.SMTP("localhost", 1025) as server:
            server.send_message(msg)
        print(f"[EMAIL SENT] → {to_email}")
    except Exception as e:
        print(f"[EMAIL ERROR] → {e}")


# --- Daily Reminder Task ---
@celery.task
def send_daily_reminders():
    send_email(
        "test@example.com",
        "Test Mail",
        "<h1>MailHog is working 🚀</h1>"
    )
    print("TEST EMAIL SENT")
    return {"status": "test done"}


# --- Monthly Report Task ---
@celery.task
def send_monthly_report():
    from controllers.models import Appointment, Doctor

    today = date.today()
    first_day = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
    last_day = today.replace(day=1) - timedelta(days=1)

    doctors = Doctor.query.filter_by(is_active=True).all()
    reports_sent = 0

    for doctor in doctors:
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date >= first_day,
            Appointment.appointment_date <= last_day
        ).all()

        if not appointments:
            continue

        total = len(appointments)

        report_html = f"""
        <h2>Monthly Report - Dr. {doctor.name}</h2>
        <p>Total Appointments: {total}</p>
        """

        # 📬 Send email
        send_email(doctor.email, "Monthly Report", report_html)

        reports_sent += 1

    return {'reports_sent': reports_sent}


# --- CSV Export Task ---
@celery.task
def export_patient_csv(patient_id):
    from controllers.models import Appointment, Doctor, Patient

    patient = Patient.query.get(patient_id)
    if not patient:
        return {'error': 'Patient not found'}

    appointments = Appointment.query.filter_by(patient_id=patient_id).all()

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

    filepath = f'exports/patient_{patient_id}.csv'
    os.makedirs('exports', exist_ok=True)

    with open(filepath, 'w') as f:
        f.write(output.getvalue())

    # 📬 Notify user
    send_email(
        patient.email,
        "CSV Export Ready",
        f"<p>Your report is ready at: {filepath}</p>"
    )

    return {'status': 'completed', 'filepath': filepath}