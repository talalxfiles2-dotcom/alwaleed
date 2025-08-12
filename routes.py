import os
import json
from datetime import datetime
from flask import render_template, request, jsonify, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import inch
from io import BytesIO
import base64

from app import app, db
from models import Student, Subject, Unit, Lesson, StudySchedule, Achievement

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_or_create_student():
    student = Student.query.first()
    if not student:
        # Create default subjects
        student = Student(name="طالب جديد")
        db.session.add(student)
        db.session.commit()
        
        # Create default subjects
        subjects_data = [
            {"name": "advanced_math", "name_ar": "الرياضيات المتقدمة", "icon": "fas fa-calculator", "color": "#007bff"},
            {"name": "physics", "name_ar": "الفيزياء", "icon": "fas fa-atom", "color": "#dc3545"},
            {"name": "chemistry", "name_ar": "الكيمياء", "icon": "fas fa-flask", "color": "#ffc107"},
            {"name": "biology", "name_ar": "الأحياء", "icon": "fas fa-dna", "color": "#17a2b8"}
        ]
        
        for subject_data in subjects_data:
            subject = Subject(
                student_id=student.id,
                name=subject_data["name"],
                name_ar=subject_data["name_ar"],
                icon=subject_data["icon"],
                color=subject_data["color"]
            )
            db.session.add(subject)
        
        db.session.commit()
    
    return student

@app.route('/')
def index():
    student = get_or_create_student()
    subjects = Subject.query.filter_by(student_id=student.id).all()
    
    # Calculate overall progress
    total_progress = 0
    if subjects:
        total_progress = sum(subject.progress_percentage for subject in subjects) / len(subjects)
    
    return render_template('index.html', student=student, subjects=subjects, total_progress=total_progress)

@app.route('/save_profile', methods=['POST'])
def save_profile():
    student = get_or_create_student()
    
    # Update name
    if 'name' in request.form:
        student.name = request.form['name']
    
    # Handle profile image upload
    if 'profile_image' in request.files:
        file = request.files['profile_image']
        if file and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to avoid conflicts
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            student.profile_image = filename
    
    db.session.commit()
    return jsonify({"success": True, "message": "تم حفظ الملف الشخصي بنجاح"})

@app.route('/save_theme', methods=['POST'])
def save_theme():
    student = get_or_create_student()
    data = request.get_json()
    
    student.theme_color = data.get('theme_color', student.theme_color)
    student.background_color = data.get('background_color', student.background_color)
    student.text_color = data.get('text_color', student.text_color)
    student.dark_mode = data.get('dark_mode', student.dark_mode)
    
    db.session.commit()
    return jsonify({"success": True, "message": "تم حفظ إعدادات المظهر بنجاح"})

@app.route('/subject/<int:subject_id>')
def subject_detail(subject_id):
    student = get_or_create_student()
    subject = Subject.query.get_or_404(subject_id)
    units = Unit.query.filter_by(subject_id=subject_id).order_by(Unit.order_index).all()
    
    # Get lessons for each unit
    for unit in units:
        unit.lessons = Lesson.query.filter_by(unit_id=unit.id).order_by(Lesson.order_index).all()
    
    return render_template('subject.html', student=student, subject=subject, units=units)

@app.route('/add_unit', methods=['POST'])
def add_unit():
    data = request.get_json()
    subject_id = data.get('subject_id')
    unit_name = data.get('unit_name')
    
    # Get the next order index
    last_unit = Unit.query.filter_by(subject_id=subject_id).order_by(Unit.order_index.desc()).first()
    order_index = (last_unit.order_index + 1) if last_unit else 0
    
    unit = Unit(
        subject_id=subject_id,
        name=unit_name,
        order_index=order_index
    )
    db.session.add(unit)
    db.session.commit()
    
    # Update subject total units
    subject = Subject.query.get(subject_id)
    subject.total_units = Unit.query.filter_by(subject_id=subject_id).count()
    db.session.commit()
    
    return jsonify({"success": True, "unit_id": unit.id})

@app.route('/add_lesson', methods=['POST'])
def add_lesson():
    data = request.get_json()
    unit_id = data.get('unit_id')
    lesson_name = data.get('lesson_name')
    
    # Get the next order index
    last_lesson = Lesson.query.filter_by(unit_id=unit_id).order_by(Lesson.order_index.desc()).first()
    order_index = (last_lesson.order_index + 1) if last_lesson else 0
    
    lesson = Lesson(
        unit_id=unit_id,
        name=lesson_name,
        order_index=order_index
    )
    db.session.add(lesson)
    db.session.commit()
    
    # Update unit total lessons
    unit = Unit.query.get(unit_id)
    unit.total_lessons = Lesson.query.filter_by(unit_id=unit_id).count()
    db.session.commit()
    
    return jsonify({"success": True, "lesson_id": lesson.id})

@app.route('/start_lesson', methods=['POST'])
def start_lesson():
    data = request.get_json()
    lesson_id = data.get('lesson_id')
    
    lesson = Lesson.query.get(lesson_id)
    if lesson and not lesson.start_date:
        lesson.start_date = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": "تم تسجيل بداية الدرس بنجاح",
            "start_date": lesson.start_date.strftime('%Y-%m-%d %H:%M')
        })
    
    return jsonify({"success": False, "message": "فشل في تسجيل بداية الدرس"})

@app.route('/complete_lesson', methods=['POST'])
def complete_lesson():
    data = request.get_json()
    lesson_id = data.get('lesson_id')
    
    lesson = Lesson.query.get(lesson_id)
    lesson.completed = True
    lesson.completion_date = datetime.utcnow()
    
    # Update unit progress
    unit = Unit.query.get(lesson.unit_id)
    completed_lessons = Lesson.query.filter_by(unit_id=unit.id, completed=True).count()
    total_lessons = Lesson.query.filter_by(unit_id=unit.id).count()
    
    if total_lessons > 0:
        unit.progress_percentage = (completed_lessons / total_lessons) * 100
        unit.completed_lessons = completed_lessons
    
    # Update subject progress
    subject = Subject.query.get(unit.subject_id)
    units = Unit.query.filter_by(subject_id=subject.id).all()
    total_progress = sum(u.progress_percentage for u in units)
    subject.progress_percentage = total_progress / len(units) if units else 0
    
    # Award points
    student = get_or_create_student()
    student.total_points += 10  # 10 points per lesson
    
    db.session.commit()
    
    return jsonify({
        "success": True, 
        "unit_progress": unit.progress_percentage,
        "subject_progress": subject.progress_percentage,
        "points": student.total_points
    })

@app.route('/edit_unit_name', methods=['POST'])
def edit_unit_name():
    data = request.get_json()
    unit_id = data.get('unit_id')
    new_name = data.get('new_name')
    
    unit = Unit.query.get(unit_id)
    if unit and new_name.strip():
        unit.name = new_name.strip()
        db.session.commit()
        return jsonify({"success": True, "message": "تم تحديث اسم الوحدة بنجاح"})
    
    return jsonify({"success": False, "message": "فشل في تحديث اسم الوحدة"})

@app.route('/edit_lesson_name', methods=['POST'])
def edit_lesson_name():
    data = request.get_json()
    lesson_id = data.get('lesson_id')
    new_name = data.get('new_name')
    
    lesson = Lesson.query.get(lesson_id)
    if lesson and new_name.strip():
        lesson.name = new_name.strip()
        db.session.commit()
        return jsonify({"success": True, "message": "تم تحديث اسم الدرس بنجاح"})
    
    return jsonify({"success": False, "message": "فشل في تحديث اسم الدرس"})

@app.route('/save_notes', methods=['POST'])
def save_notes():
    data = request.get_json()
    notes_type = data.get('type')  # 'lesson' or 'unit'
    item_id = data.get('id')
    notes = data.get('notes')
    
    if notes_type == 'lesson':
        lesson = Lesson.query.get(item_id)
        lesson.notes = notes
    elif notes_type == 'unit':
        unit = Unit.query.get(item_id)
        unit.notes = notes
    
    db.session.commit()
    return jsonify({"success": True, "message": "تم حفظ الملاحظات بنجاح"})

@app.route('/statistics')
def statistics():
    student = get_or_create_student()
    subjects = Subject.query.filter_by(student_id=student.id).all()
    
    # Calculate statistics
    total_lessons = sum(Lesson.query.filter_by(unit_id=unit.id).count() 
                       for subject in subjects 
                       for unit in Unit.query.filter_by(subject_id=subject.id).all())
    
    completed_lessons = sum(Lesson.query.filter_by(unit_id=unit.id, completed=True).count() 
                           for subject in subjects 
                           for unit in Unit.query.filter_by(subject_id=subject.id).all())
    
    achievements = Achievement.query.filter_by(student_id=student.id).all()
    
    stats = {
        'total_lessons': total_lessons,
        'completed_lessons': completed_lessons,
        'completion_rate': (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0,
        'total_points': student.total_points,
        'achievements_count': len(achievements)
    }
    
    return render_template('statistics.html', student=student, subjects=subjects, stats=stats, achievements=achievements)

@app.route('/schedule')
def schedule():
    student = get_or_create_student()
    subjects = Subject.query.filter_by(student_id=student.id).all()
    schedules = StudySchedule.query.filter_by(student_id=student.id).order_by(StudySchedule.scheduled_date).all()
    
    return render_template('schedule.html', student=student, subjects=subjects, schedules=schedules)

@app.route('/add_schedule', methods=['POST'])
def add_schedule():
    student = get_or_create_student()
    data = request.get_json()
    
    schedule = StudySchedule(
        student_id=student.id,
        subject_id=data.get('subject_id'),
        title=data.get('title'),
        description=data.get('description'),
        scheduled_date=datetime.fromisoformat(data.get('scheduled_date'))
    )
    
    db.session.add(schedule)
    db.session.commit()
    
    return jsonify({"success": True, "message": "تم إضافة الموعد بنجاح"})

@app.route('/export_pdf')
def export_pdf():
    student = get_or_create_student()
    subjects = Subject.query.filter_by(student_id=student.id).all()
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    
    # Create content
    content = []
    
    # Title
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        alignment=2,  # Right alignment for Arabic
        fontSize=24,
        spaceAfter=30
    )
    content.append(Paragraph(f"تقرير التقدم الدراسي - {student.name}", title_style))
    content.append(Spacer(1, 20))
    
    # Student info
    content.append(Paragraph(f"اسم الطالب: {student.name}", styles['Normal']))
    content.append(Paragraph(f"إجمالي النقاط: {student.total_points}", styles['Normal']))
    content.append(Spacer(1, 20))
    
    # Subjects progress
    for subject in subjects:
        content.append(Paragraph(f"المادة: {subject.name_ar}", styles['Heading2']))
        content.append(Paragraph(f"نسبة الإنجاز: {subject.progress_percentage:.1f}%", styles['Normal']))
        content.append(Spacer(1, 10))
    
    doc.build(content)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"study_progress_{student.name}.pdf",
        mimetype='application/pdf'
    )

@app.route('/get_data')
def get_data():
    """API endpoint to get all data for local storage sync"""
    student = get_or_create_student()
    subjects = Subject.query.filter_by(student_id=student.id).all()
    
    data = {
        'student': {
            'name': student.name,
            'profile_image': student.profile_image,
            'theme_color': student.theme_color,
            'background_color': student.background_color,
            'text_color': student.text_color,
            'dark_mode': student.dark_mode,
            'total_points': student.total_points
        },
        'subjects': []
    }
    
    for subject in subjects:
        units = Unit.query.filter_by(subject_id=subject.id).all()
        subject_data = {
            'id': subject.id,
            'name': subject.name,
            'name_ar': subject.name_ar,
            'progress_percentage': subject.progress_percentage,
            'units': []
        }
        
        for unit in units:
            lessons = Lesson.query.filter_by(unit_id=unit.id).all()
            unit_data = {
                'id': unit.id,
                'name': unit.name,
                'progress_percentage': unit.progress_percentage,
                'lessons': [
                    {
                        'id': lesson.id,
                        'name': lesson.name,
                        'completed': lesson.completed,
                        'start_date': lesson.start_date.isoformat() if lesson.start_date else None,
                        'completion_date': lesson.completion_date.isoformat() if lesson.completion_date else None,
                        'notes': lesson.notes
                    } for lesson in lessons
                ]
            }
            subject_data['units'].append(unit_data)
        
        data['subjects'].append(subject_data)
    
    return jsonify(data)

@app.route('/update_lesson_progress', methods=['POST'])
def update_lesson_progress():
    data = request.get_json()
    lesson_id = data.get('lesson_id')
    progress = float(data.get('progress', 0))
    
    # Validate progress value
    progress = max(0.0, min(100.0, progress))
    
    lesson = Lesson.query.get_or_404(lesson_id)
    lesson.progress_percentage = progress
    
    # Update completion status
    if progress == 100:
        lesson.completed = True
        if not lesson.completion_date:
            lesson.completion_date = datetime.now()
    else:
        lesson.completed = False
        lesson.completion_date = None
    
    db.session.commit()
    
    # Update unit progress
    unit = Unit.query.get(lesson.unit_id)
    if unit:
        lessons = Lesson.query.filter_by(unit_id=unit.id).all()
        if lessons:
            total_progress = sum(l.progress_percentage or 0 for l in lessons)
            unit.progress_percentage = total_progress / len(lessons)
            unit.completed_lessons = sum(1 for l in lessons if l.completed)
            unit.total_lessons = len(lessons)
        
        # Update subject progress
        subject = Subject.query.get(unit.subject_id)
        if subject:
            units = Unit.query.filter_by(subject_id=subject.id).all()
            if units:
                total_progress = sum(u.progress_percentage or 0 for u in units)
                subject.progress_percentage = total_progress / len(units)
                subject.completed_units = sum(1 for u in units if u.progress_percentage == 100)
                subject.total_units = len(units)
        
        db.session.commit()
    
    return jsonify({"success": True, "message": "تم تحديث مستوى الإكمال بنجاح"})
