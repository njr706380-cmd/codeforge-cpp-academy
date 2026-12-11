from flask import Blueprint, render_template, jsonify, request, g
import json, os
from app.core.database import db_session
from app.models import StudentProfile
from app.services.sandbox import run_cpp_code

bp = Blueprint('learning', __name__)

# --- 1. أكاديمية الأساسيات ---
@bp.route('/cpp-basics')
def cpp_basics_menu():
    with open('content/courses/cpp_basics.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    return render_template('cpp_basics_menu.html', data=data)

@bp.route('/cpp-basics/<string:lesson_id>')
def cpp_basics_lesson(lesson_id):
    filepath = f"content/courses/cpp_basics/{lesson_id}.json"
    if not os.path.exists(filepath): return "الدرس قيد الإنشاء", 404
    with open(filepath, 'r', encoding='utf-8') as f:
        lesson_data = json.load(f)
    return render_template('cpp_basics_lesson.html', lesson=lesson_data)

# --- 2. مركز الامتحانات (جديد) ---
@bp.route('/exams')
def exams_menu():
    with open('content/courses/exams.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    return render_template('exams_menu.html', data=data)

@bp.route('/exams/<string:exam_id>')
def exam_view(exam_id):
    with open('content/courses/exams.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    exam = next((e for e in data['exams'] if e['id'] == exam_id), None)
    if not exam: return "الامتحان غير موجود", 404
    return render_template('exam_view.html', exam=exam)

# --- 3. قائمة الإنجازات (To-Do) ---
@bp.route('/todos')
def todos_view():
    return render_template('todos.html')

# --- 4. محرك تشغيل الكود (مشترك) ---

@bp.route('/editor')
def editor():
    return render_template('editor.html')

@bp.route('/run_code', methods=['POST'])
def run_code():
    data = request.json
    code = data.get('code')
    if not code: return jsonify({'error': 'No code'}), 400
    
    # تشغيل الكود في بيئة معزولة
    result = run_cpp_code(code)
    
    return jsonify({
        'output': result['output'], 
        'type': 'error' if result['type'] in ['error', 'compile_error', 'timeout'] else 'success'
    })

# --- 5. تصحيح الامتحانات (ذكي) ---
@bp.route('/api/evaluate_exam', methods=['POST'])
def evaluate_exam():
    data = request.json
    code = data.get('code')
    expected = data.get('expected').strip()
    
    result = run_cpp_code(code)
    
    if result['type'] == 'compile_error':
        # تبسيط رسالة الخطأ للمبتدئين
        error_msg = result['output']
        if "expected ';'" in error_msg:
            error_msg = "خطأ في التجميع: نسيت وضع الفاصلة المنقوطة (;) في نهاية أحد الأسطر."
        elif "was not declared" in error_msg:
            error_msg = "خطأ في التجميع: استخدمت متغير أو دالة لم يتم تعريفها مسبقاً."
        
        return jsonify({
            'success': False, 
            'message': error_msg, 
            'type': 'compile_error'
        })
        
    elif result['type'] == 'success':
        actual_output = result['output'].strip()
        if actual_output == expected:
            return jsonify({
                'success': True, 
                'message': '🎉 إجابة صحيحة! لقد نجحت في الامتحان.', 
                'type': 'success'
            })
        else:
            return jsonify({
                'success': False, 
                'message': f'❌ إجابة خاطئة. الناتج المتوقع هو [{expected}] ولكن الكود يطبع [{actual_output}]. تأكد من المطلوب.', 
                'type': 'wrong_output'
            })
    else:
        return jsonify({'success': False, 'message': result['output'], 'type': 'error'})
