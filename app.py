import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configure upload folder
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Configure the database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///study_tracker.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize the app with the extension
db.init_app(app)

with app.app_context():
    # Import models to ensure tables are created
    import models
    try:
        db.drop_all()  # Drop all tables to ensure clean state
    except:
        pass
    db.create_all()  # Create all tables with updated schema
    
    # Initialize basic data if not exists
    from models import Student, Subject
    if not Student.query.first():
        # Create default student
        student = Student(
            name="الطالب",
            theme_color="#0d6efd",
            dark_mode=False,
            total_points=0
        )
        db.session.add(student)
        
        # Create the four subjects
        subjects_data = [
            {"name": "الرياضيات المتقدمة", "name_ar": "الرياضيات المتقدمة", "icon": "fas fa-calculator", "color": "#0d6efd"},
            {"name": "الفيزياء", "name_ar": "الفيزياء", "icon": "fas fa-atom", "color": "#dc3545"},
            {"name": "الكيمياء", "name_ar": "الكيمياء", "icon": "fas fa-flask", "color": "#fd7e14"},
            {"name": "الأحياء", "name_ar": "الأحياء", "icon": "fas fa-leaf", "color": "#20c997"}
        ]
        
        for subject_data in subjects_data:
            subject = Subject(
                name=subject_data["name"],
                name_ar=subject_data["name_ar"],
                icon=subject_data["icon"],
                color=subject_data["color"],
                student_id=1
            )
            db.session.add(subject)
        
        db.session.commit()

# Import routes
import routes

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
