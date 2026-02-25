import unittest
from clinic_app.app import app
from clinic_app.models import db, Patient, Session, Payment
from datetime import datetime

class ClinicTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app = app.test_client()
        with app.app_context():
            db.create_all()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def test_add_patient(self):
        response = self.app.post('/patient/add', data=dict(
            name='John Doe',
            email='john@example.com',
            phone='1234567890'
        ), follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        with app.app_context():
            patient = Patient.query.first()
            self.assertIsNotNone(patient)
            self.assertEqual(patient.name, 'John Doe')

    def test_debt_calculation(self):
        with app.app_context():
            patient = Patient(name='Jane Doe')
            db.session.add(patient)
            db.session.commit()

            # Add session (debt)
            session = Session(patient_id=patient.id, date=datetime.utcnow(), duration=60, fee=100.0)
            db.session.add(session)
            db.session.commit()

            # Refresh patient to calculate property
            patient = db.session.merge(patient)
            self.assertEqual(patient.total_debt, 100.0)

            # Add payment (reduce debt)
            payment = Payment(patient_id=patient.id, date=datetime.utcnow(), amount=50.0, receipt_number='REC001')
            db.session.add(payment)
            db.session.commit()

            # Refresh
            patient = db.session.merge(patient)
            self.assertEqual(patient.total_debt, 50.0)

    def test_receipt_generation(self):
        with app.app_context():
            patient = Patient(name='Jane Doe')
            db.session.add(patient)
            db.session.commit()

            payment = Payment(patient_id=patient.id, date=datetime.utcnow(), amount=50.0, receipt_number='REC001')
            db.session.add(payment)
            db.session.commit()

            payment_id = payment.id

        response = self.app.get(f'/receipt/{payment_id}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Content-Type'], 'application/pdf')

if __name__ == '__main__':
    unittest.main()
