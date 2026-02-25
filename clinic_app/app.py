from flask import Flask, render_template, request, redirect, url_for, flash, make_response
from clinic_app.models import db, Patient, Session, Payment
from clinic_app.utils import get_receipt_pdf_bytes
from datetime import datetime
import os
import uuid

app = Flask(__name__)

# Explicitly define DB path to avoid instance_path ambiguity
basedir = os.path.abspath(os.path.dirname(__file__))
project_root = os.path.dirname(basedir)
instance_path = os.path.join(project_root, 'instance')
try:
    os.makedirs(instance_path)
except OSError:
    pass

db_path = os.path.join(instance_path, 'clinic.db')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SECRET_KEY'] = 'dev-key-change-this'
db.init_app(app)

@app.route('/')
def index():
    patients = Patient.query.all()
    return render_template('index.html', patients=patients)

@app.route('/patient/add', methods=('GET', 'POST'))
def add_patient():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form.get('email')
        phone = request.form.get('phone')

        patient = Patient(name=name, email=email, phone=phone)
        db.session.add(patient)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_patient.html')

@app.route('/patient/<int:id>')
def patient_detail(id):
    patient = Patient.query.get_or_404(id)
    sessions = sorted(patient.sessions, key=lambda x: x.date, reverse=True)
    payments = sorted(patient.payments, key=lambda x: x.date, reverse=True)
    return render_template('patient_detail.html', patient=patient, sessions=sessions, payments=payments)

@app.route('/session/add/<int:patient_id>', methods=('GET', 'POST'))
def add_session(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    if request.method == 'POST':
        date_str = request.form['date']
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            date = datetime.utcnow() # Fallback

        duration = int(request.form['duration'])
        notes = request.form.get('notes')
        fee = float(request.form['fee'])

        session = Session(patient_id=patient.id, date=date, duration=duration, notes=notes, fee=fee)
        db.session.add(session)
        db.session.commit()
        return redirect(url_for('patient_detail', id=patient.id))
    return render_template('add_session.html', patient=patient)

@app.route('/payment/add/<int:patient_id>', methods=('GET', 'POST'))
def add_payment(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    if request.method == 'POST':
        amount = float(request.form['amount'])
        # Basic receipt number generation if not provided, though ideally we should auto-generate
        receipt_number = request.form.get('receipt_number')
        if not receipt_number:
            receipt_number = str(uuid.uuid4())[:8].upper()

        date_str = request.form.get('date')
        if date_str:
             try:
                date = datetime.strptime(date_str, '%Y-%m-%d')
             except ValueError:
                date = datetime.utcnow()
        else:
             date = datetime.utcnow()

        payment = Payment(patient_id=patient.id, amount=amount, receipt_number=receipt_number, date=date)
        db.session.add(payment)
        db.session.commit()
        return redirect(url_for('patient_detail', id=patient.id))
    return render_template('add_payment.html', patient=patient)

@app.route('/receipt/<int:payment_id>')
def download_receipt(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    pdf_bytes = get_receipt_pdf_bytes(payment)
    response = make_response(pdf_bytes)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=receipt_{payment.receipt_number}.pdf'
    return response

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
