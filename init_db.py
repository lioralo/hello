from clinic_app.app import app, db
import os

# Ensure instance folder exists
instance_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
try:
    os.makedirs(instance_path)
except OSError:
    pass

with app.app_context():
    db.create_all()
    print(f"Database tables created at {app.config['SQLALCHEMY_DATABASE_URI']}")
