#!/usr/bin/env python3
"""
Initialize the database with basic subjects and student data
"""
from app import app, db
from models import Student, Subject

def initialize_data():
    with app.app_context():
        # Check if data already exists
        if Student.query.first():
            print("Data already exists")
            return
            
        # Create default student
        student = Student(
            name="الطالب",
            email="student@example.com",
            points=0,
            theme_color="#0d6efd",
            dark_mode=False
        )
        db.session.add(student)
        
        # Create the five subjects
        subjects_data = [
            {"name": "الرياضيات المتقدمة", "icon": "fas fa-calculator", "color": "#0d6efd"},
            {"name": "الرياضيات الأساسية", "icon": "fas fa-square-root-alt", "color": "#198754"},
            {"name": "الفيزياء", "icon": "fas fa-atom", "color": "#dc3545"},
            {"name": "الكيمياء", "icon": "fas fa-flask", "color": "#fd7e14"},
            {"name": "الأحياء", "icon": "fas fa-leaf", "color": "#20c997"}
        ]
        
        for i, subject_data in enumerate(subjects_data, 1):
            subject = Subject(
                name=subject_data["name"],
                icon=subject_data["icon"],
                color=subject_data["color"],
                order_index=i,
                student_id=1  # Link to the default student
            )
            db.session.add(subject)
        
        db.session.commit()
        print("Database initialized successfully with subjects!")

if __name__ == "__main__":
    initialize_data()