from app import db
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Float
from datetime import datetime

class Student(db.Model):
    __tablename__ = 'students'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    profile_image = Column(String(255))
    theme_color = Column(String(7), default='#007bff')
    background_color = Column(String(7), default='#ffffff')
    text_color = Column(String(7), default='#333333')
    dark_mode = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    total_points = Column(Integer, default=0)

class Subject(db.Model):
    __tablename__ = 'subjects'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, db.ForeignKey('students.id'), nullable=False)
    name = Column(String(255), nullable=False)
    name_ar = Column(String(255), nullable=False)
    icon = Column(String(100))
    color = Column(String(7))
    total_units = Column(Integer, default=0)
    completed_units = Column(Integer, default=0)
    progress_percentage = Column(Float, default=0.0)
    start_date = Column(DateTime)
    end_date = Column(DateTime)

class Unit(db.Model):
    __tablename__ = 'units'
    
    id = Column(Integer, primary_key=True)
    subject_id = Column(Integer, db.ForeignKey('subjects.id'), nullable=False)
    name = Column(String(255), nullable=False)
    order_index = Column(Integer, default=0)
    total_lessons = Column(Integer, default=0)
    completed_lessons = Column(Integer, default=0)
    progress_percentage = Column(Float, default=0.0)
    notes = Column(Text)
    start_date = Column(DateTime)
    end_date = Column(DateTime)

class Lesson(db.Model):
    __tablename__ = 'lessons'
    
    id = Column(Integer, primary_key=True)
    unit_id = Column(Integer, db.ForeignKey('units.id'), nullable=False)
    name = Column(String(255), nullable=False)
    order_index = Column(Integer, default=0)
    completed = Column(Boolean, default=False)
    progress_percentage = Column(Float, default=0.0)  # 0-100 for lesson progress
    start_date = Column(DateTime)
    completion_date = Column(DateTime)
    notes = Column(Text)
    difficulty_rating = Column(Integer, default=0)  # 1-5 scale

class StudySchedule(db.Model):
    __tablename__ = 'study_schedules'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, db.ForeignKey('students.id'), nullable=False)
    subject_id = Column(Integer, db.ForeignKey('subjects.id'))
    title = Column(String(255), nullable=False)
    description = Column(Text)
    scheduled_date = Column(DateTime, nullable=False)
    completed = Column(Boolean, default=False)
    reminder_sent = Column(Boolean, default=False)

class Achievement(db.Model):
    __tablename__ = 'achievements'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, db.ForeignKey('students.id'), nullable=False)
    badge_name = Column(String(255), nullable=False)
    badge_icon = Column(String(100))
    description = Column(Text)
    earned_date = Column(DateTime, default=datetime.utcnow)
    points_awarded = Column(Integer, default=0)
