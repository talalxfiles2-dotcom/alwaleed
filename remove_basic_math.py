#!/usr/bin/env python3
"""
Remove Basic Math subject from the database
"""
from app import app, db
from models import Subject, Unit, Lesson

def remove_basic_math_subject():
    with app.app_context():
        # Find the basic math subject
        basic_math = Subject.query.filter(
            (Subject.name_ar.like('%الرياضيات الأساسية%')) |
            (Subject.name.like('%basic_math%')) |
            (Subject.name_ar.like('%الأساسية%'))
        ).first()
        
        if basic_math:
            print(f"Found subject: {basic_math.name_ar}")
            
            # Delete all lessons in units of this subject
            units = Unit.query.filter_by(subject_id=basic_math.id).all()
            for unit in units:
                lessons = Lesson.query.filter_by(unit_id=unit.id).all()
                for lesson in lessons:
                    db.session.delete(lesson)
                    print(f"Deleted lesson: {lesson.name}")
                db.session.delete(unit)
                print(f"Deleted unit: {unit.name}")
            
            # Delete the subject
            db.session.delete(basic_math)
            print(f"Deleted subject: {basic_math.name_ar}")
            
            db.session.commit()
            print("Successfully removed Basic Math subject!")
        else:
            print("Basic Math subject not found")

if __name__ == "__main__":
    remove_basic_math_subject()