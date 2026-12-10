import os

# --- 1. BACKEND ROUTES (main.py) ---
main_py = """
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from app import db
from app.models import Stage, Lesson, UserProgress
from datetime import datetime
import tempfile, subprocess, os

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home(): return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard(): return render_template('dashboard.html')

@main_bp.route('/path')
@login_required
def learning_path():
    stages = Stage.query.order_by(Stage.order).all()
    completed = [p.lesson_id for p in UserProgress.query.filter_by(user_id=current_user.id, completed=True).all()]
    return render_template('learning_path.html', stages=stages, completed_lessons=completed)

@main_bp.route('/lesson/<int:lesson_id>')
@login_required
def view_lesson(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    prog = UserProgress.query.filter_by(user_id=current_user.id, lesson_id=lesson.id).first()
    return render_template('lesson.html', lesson=lesson, is_completed=prog.completed if prog else False)

@main_bp.route('/lesson/<int:lesson_id>/complete', methods=['POST'])
@login_required
def complete_lesson(lesson_id):
    prog = UserProgress.query.filter_by(user_id=current_user.id, lesson_id=lesson_id).first()
    if not prog:
        prog = UserProgress(user_id=current_user.id, lesson_id=lesson_id, completed=True, completed_at=datetime.utcnow())
        db.session.add(prog)
    elif not prog.completed:
        prog.completed = True
        prog.completed_at = datetime.utcnow()
    total = Lesson.query.count()
    comp = UserProgress.query.filter_by(user_id=current_user.id, completed=True).count()
    if total > 0: current_user.progress = int((comp / total) * 100)
    db.session.commit()
    flash('تم إكمال الدرس بنجاح!', 'success')
    return redirect(url_for('main.learning_path'))

@main_bp.route('/playground')
@login_required
def playground(): return render_template('playground.html')

@main_bp.route('/api/run_code', methods=['POST'])
@login_required
def run_code():
    if not current_app.config.get('ENABLE_CODE_EXECUTION', False):
        return jsonify({'status': 'error', 'output': '⚠️ التنفيذ معطل افتراضياً للحماية.\\nلتفعيله، اذهب إلى config.py وغير ENABLE_CODE_EXECUTION إلى True.'})
    code = request.get_json().get('code', '')
    if len(code) > 10000: return jsonify({'status': 'error', 'output': 'الكود طويل جداً.'})
    tmp = os.environ.get('PREFIX', '/tmp') + '/tmp'
    if not os.path.exists(tmp): os.makedirs(tmp)
    with tempfile.TemporaryDirectory(dir=tmp) as wd:
        src, out = os.path.join(wd, 'main.cpp'), os.path.join(wd, 'main.out')
        with open(src, 'w') as f: f.write(code)
        try:
            c = subprocess.run(['clang++', src, '-o', out], capture_output=True, text=True, timeout=10)
            if c.returncode != 0: return jsonify({'status': 'error', 'output': c.stderr})
            r = subprocess.run([out], capture_output=True, text=True, timeout=5)
            return jsonify({'status': 'success', 'output': r.stdout + r.stderr})
        except subprocess.TimeoutExpired: return jsonify({'status': 'error', 'output': 'انتهى وقت التنفيذ (5 ثوانٍ).'})
        except Exception as e: return jsonify({'status': 'error', 'output': str(e)})
"""

# --- 2. FRONTEND (HTML) ---
base_html = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CODEFORGE - C++</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar">
        <div class="logo"><a href="{{ url_for('main.home') }}">CODEFORGE</a></div>
        <div class="nav-links">
            {% if current_user.is_authenticated %}
                <a href="{{ url_for('main.dashboard') }}">الرئيسية</a>
                <a href="{{ url_for('main.learning_path') }}">المسار</a>
                <a href="{{ url_for('main.playground') }}">المحرر</a>
                <a href="{{ url_for('auth.logout') }}" class="btn-logout">خروج</a>
            {% else %}
                <a href="{{ url_for('auth.login') }}">دخول</a>
                <a href="{{ url_for('auth.register') }}">حساب جديد</a>
            {% endif %}
        </div>
    </nav>
    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
          {% if messages %}
            {% for category, message in messages %}
              <div class="alert alert-{{ category }}">{{ message }}</div>
            {% endfor %}
          {% endif %}
        {% endwith %}
        {% block content %}{% endblock %}
    </div>
</body>
</html>"""

index_html = """{% extends "base.html" %}{% block content %}
<div class="hero glass-panel">
    <h1 class="glow-text">CODEFORGE</h1>
    <h2>C++ ACADEMY</h2>
    <p>Learn the Logic. Write the Code. Build Your Future.</p>
    <div class="action-buttons">
        <a href="{{ url_for('auth.register') }}" class="btn btn-primary">ابدأ الآن</a>
        <a href="{{ url_for('auth.login') }}" class="btn btn-secondary">تسجيل الدخول</a>
    </div>
</div>
{% endblock %}"""

login_html = """{% extends "base.html" %}{% block content %}
<div class="glass-panel auth-box">
    <h2 class="text-pink">تسجيل الدخول</h2>
    <form method="POST">
        <div class="input-group"><label>اسم المستخدم</label><input type="text" name="username" required></div>
        <div class="input-group"><label>كلمة المرور</label><input type="password" name="password" required></div>
        <button type="submit" class="btn btn-primary w-100">دخول</button>
    </form>
    <p class="text-center mt-3">ليس لديك حساب؟ <a href="{{ url_for('auth.register') }}" class="text-cyan">سجل الآن</a></p>
</div>
{% endblock %}"""

register_html = """{% extends "base.html" %}{% block content %}
<div class="glass-panel auth-box">
    <h2 class="text-cyan">حساب جديد</h2>
    <form method="POST">
        <div class="input-group"><label>اسم المستخدم</label><input type="text" name="username" required></div>
        <div class="input-group"><label>كلمة المرور</label><input type="password" name="password" required></div>
        <button type="submit" class="btn btn-primary w-100">إنشاء الحساب</button>
    </form>
    <p class="text-center mt-3">لديك حساب؟ <a href="{{ url_for('auth.login') }}" class="text-pink">دخول</a></p>
</div>
{% endblock %}"""

dashboard_html = """{% extends "base.html" %}{% block content %}
<div class="dashboard-header">
    <h1>أهلاً بك، <span class="text-cyan">{{ current_user.username }}</span> 👋</h1>
    <p>استعد لتعلم البرمجة</p>
</div>
<div class="stats-grid">
    <div class="glass-panel stat-card">
        <h3>مستوى التقدم</h3>
        <div class="circle-progress" style="--p: {{ current_user.progress }};">
            <span>{{ current_user.progress }}%</span>
        </div>
    </div>
    <div class="glass-panel stat-card">
        <h3>روابط سريعة</h3>
        <a href="{{ url_for('main.learning_path') }}" class="btn btn-primary w-100 mb-2">متابعة المسار</a>
        <a href="{{ url_for('main.playground') }}" class="btn btn-secondary w-100">فتح المحرر</a>
    </div>
</div>
{% endblock %}"""

path_html = """{% extends "base.html" %}{% block content %}
<h1 class="page-title text-center">مسار التعلم</h1>
<div class="stages-container">
{% for stage in stages %}
    <div class="glass-panel stage-card">
        <div class="stage-header">
            <h3 class="text-cyan">المرحلة {{ stage.order }}: {{ stage.title_ar }}</h3>
            <span class="text-pink">{{ stage.title_en }}</span>
        </div>
        <ul class="lesson-list">
            {% for lesson in stage.lessons %}
            <li class="lesson-item {% if lesson.id in completed_lessons %}completed{% endif %}">
                <div>
                    <strong>{% if lesson.id in completed_lessons %}✅{% else %}🔒{% endif %} {{ lesson.title_ar }}</strong>
                    <small class="d-block text-muted">{{ lesson.title_en }}</small>
                </div>
                <a href="{{ url_for('main.view_lesson', lesson_id=lesson.id) }}" class="btn btn-primary btn-sm">دخول</a>
            </li>
            {% endfor %}
        </ul>
    </div>
{% endfor %}
</div>
{% endblock %}"""

lesson_html = """{% extends "base.html" %}{% block content %}
<a href="{{ url_for('main.learning_path') }}" class="back-link text-cyan">← العودة للمسار</a>
<div class="glass-panel lesson-container">
    <h1 class="text-cyan">{{ lesson.title_ar }}</h1>
    <h2 class="text-pink">{{ lesson.title_en }}</h2>
    <hr class="divider">
    <div class="lesson-content">{{ lesson.content | safe }}</div>
    <div class="lesson-footer">
        {% if not is_completed %}
        <form method="POST" action="{{ url_for('main.complete_lesson', lesson_id=lesson.id) }}">
            <button type="submit" class="btn btn-primary w-100">إتمام الدرس والانتقال</button>
        </form>
        {% else %}
        <div class="alert alert-success">🎉 لقد أكملت هذا الدرس!</div>
        {% endif %}
    </div>
</div>
{% endblock %}"""

playground_html = """{% extends "base.html" %}{% block content %}
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/codemirror.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/theme/dracula.min.css">
<div class="glass-panel">
    <div class="playground-header">
        <h2 class="text-cyan">Code Playground</h2>
        <div class="actions">
            <button id="run-btn" class="btn btn-primary">▶ تشغيل</button>
            <button id="clear-btn" class="btn btn-secondary">مسح</button>
        </div>
    </div>
    <div class="editor-box"><textarea id="code-editor"></textarea></div>
    <div class="output-box">
        <div class="output-title">Output</div>
        <pre id="output-console">جاهز للتشغيل...</pre>
    </div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/codemirror.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/mode/clike/clike.min.js"></script>
<script src="{{ url_for('static', filename='js/playground.js') }}"></script>
{% endblock %}"""

# --- 3. FRONTEND (CSS - Next-Gen UI) ---
css_code = """
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700;900&family=Fira+Code&display=swap');
:root {
    --bg: #050914; --panel: rgba(20, 30, 55, 0.6);
    --cyan: #00f3ff; --pink: #ff007f; --text: #f8fafc; --muted: #94a3b8;
    --border: rgba(0, 243, 255, 0.15);
}
* { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Cairo', sans-serif; }
body {
    background: var(--bg);
    background-image: radial-gradient(circle at 15% 50%, rgba(0,243,255,.08), transparent 25%),
                      radial-gradient(circle at 85% 30%, rgba(255,0,127,.08), transparent 25%);
    color: var(--text); min-height: 100vh; display: flex; flex-direction: column;
}
.navbar {
    background: rgba(5, 9, 20, 0.8); backdrop-filter: blur(15px);
    padding: 1rem 2rem; display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 100;
    box-shadow: 0 4px 30px rgba(0,0,0,0.6);
}
.logo a { color: var(--cyan); font-size: 1.8rem; font-weight: 900; text-decoration: none; text-shadow: 0 0 15px rgba(0,243,255,.5); letter-spacing: 2px; }
.nav-links { display: flex; gap: 10px; flex-wrap: wrap; }
.nav-links a { color: var(--text); text-decoration: none; font-weight: 700; padding: 8px 16px; border-radius: 8px; transition: 0.3s; }
.nav-links a:hover { background: rgba(0,243,255,.1); color: var(--cyan); box-shadow: 0 0 10px rgba(0,243,255,.2); }
.btn-logout { color: var(--pink) !important; }
.container { max-width: 900px; margin: 2rem auto; padding: 0 1rem; width: 100%; flex: 1; }
.glass-panel {
    background: var(--panel); backdrop-filter: blur(20px); border: 1px solid var(--border);
    border-radius: 20px; padding: 2rem; box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    margin-bottom: 1.5rem; transition: transform 0.3s;
}
.glass-panel:hover { transform: translateY(-2px); }
.hero { text-align: center; padding: 4rem 1rem; }
.hero h1 { font-size: 4rem; color: var(--cyan); text-shadow: 0 0 25px rgba(0,243,255,.6); margin-bottom: 0.5rem; }
.hero h2 { color: var(--pink); font-size: 1.8rem; margin-bottom: 1rem; }
.hero p { color: var(--muted); font-size: 1.2rem; direction: ltr; margin-bottom: 2rem; }
.btn {
    padding: 1rem 2rem; border-radius: 12px; font-weight: 900; font-size: 1rem; cursor: pointer;
    text-decoration: none; display: inline-block; text-align: center; transition: 0.3s; border: none;
}
.btn-primary { background: linear-gradient(135deg, var(--cyan), #0077ff); color: #000; box-shadow: 0 0 20px rgba(0,243,255,.4); }
.btn-primary:hover { box-shadow: 0 0 35px rgba(0,243,255,.7); transform: scale(1.02); }
.btn-secondary { background: transparent; color: var(--pink); border: 2px solid var(--pink); }
.btn-secondary:hover { background: var(--pink); color: #000; box-shadow: 0 0 25px rgba(255,0,127,.5); }
.w-100 { width: 100%; } .mb-2 { margin-bottom: 10px; }
.action-buttons { display: flex; gap: 15px; justify-content: center; flex-wrap: wrap; }
.auth-box { max-width: 400px; margin: 3rem auto; }
.auth-box h2 { text-align: center; margin-bottom: 2rem; font-size: 1.8rem; }
.input-group { margin-bottom: 1.5rem; }
.input-group label { display: block; margin-bottom: 8px; color: var(--cyan); font-weight: 700; }
.input-group input { width: 100%; padding: 12px; border-radius: 10px; border: 1px solid var(--border); background: rgba(0,0,0,0.3); color: white; font-size: 1rem; }
.input-group input:focus { outline: none; border-color: var(--pink); box-shadow: 0 0 15px rgba(255,0,127,.3); }
.dashboard-header h1 { color: var(--text); margin-bottom: 1rem; }
.stats-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
.stat-card { text-align: center; }
.circle-progress { width: 120px; height: 120px; border-radius: 50%; background: conic-gradient(var(--cyan) calc(var(--p) * 1%), rgba(255,255,255,0.1) 0); margin: 1rem auto; display: flex; align-items: center; justify-content: center; position: relative; }
.circle-progress::before { content: ''; position: absolute; width: 100px; height: 100px; background: var(--bg); border-radius: 50%; }
.circle-progress span { position: relative; font-size: 1.5rem; font-weight: 900; color: var(--cyan); }
.stage-card { padding: 0; overflow: hidden; }
.stage-header { padding: 1.5rem; background: rgba(0,243,255,.05); border-bottom: 1px solid var(--border); }
.lesson-list { list-style: none; }
.lesson-item { padding: 1.2rem 1.5rem; display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255,255,255,0.05); }
.lesson-item.completed { background: rgba(0,243,255,.02); border-right: 4px solid var(--cyan); }
.lesson-content { line-height: 1.8; margin-top: 1rem; }
.lesson-content pre { background: #000; padding: 1rem; border-radius: 8px; color: var(--cyan); font-family: 'Fira Code', monospace; direction: ltr; text-align: left; overflow-x: auto; }
.lesson-footer { margin-top: 2rem; border-top: 1px solid var(--border); padding-top: 2rem; }
.playground-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.editor-box { border-radius: 10px; overflow: hidden; margin-bottom: 1rem; border: 1px solid var(--border); }
.CodeMirror { height: 350px !important; font-family: 'Fira Code', monospace; }
.output-box { background: #000; border-radius: 10px; border: 1px solid rgba(255,0,127,.3); }
.output-title { background: rgba(255,0,127,.1); padding: 10px; color: var(--pink); font-weight: bold; }
pre { padding: 1rem; color: #fff; font-family: monospace; margin: 0; direction: ltr; text-align: left; }
.alert { padding: 1rem; border-radius: 8px; margin-bottom: 1rem; text-align: center; font-weight: bold; }
.alert-success { background: rgba(0,243,255,.2); color: var(--cyan); border: 1px solid var(--cyan); }
.alert-error { background: rgba(239,68,68,.2); color: #fca5a5; border: 1px solid red; }
.text-cyan { color: var(--cyan); } .text-pink { color: var(--pink); }
.text-center { text-align: center; } .mt-3 { margin-top: 1rem; } .d-block { display: block; }
@media (max-width: 600px) {
    .navbar { flex-direction: column; gap: 10px; }
    .stats-grid { grid-template-columns: 1fr; }
    .hero h1 { font-size: 3rem; }
}
"""

js_code = """
document.addEventListener("DOMContentLoaded", function() {
    if(!document.getElementById("code-editor")) return;
    var editor = CodeMirror.fromTextArea(document.getElementById("code-editor"), {
        lineNumbers: true, mode: "text/x-c++src", theme: "dracula", indentUnit: 4, matchBrackets: true
    });
    editor.setValue('#include <iostream>\\nusing namespace std;\\n\\nint main() {\\n    cout << "Hello, CodeForge!" << endl;\\n    return 0;\\n}');
    
    document.getElementById("run-btn").onclick = function() {
        const out = document.getElementById("output-console");
        out.textContent = "⏳ جاري التشغيل...";
        fetch('/api/run_code', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({code: editor.getValue()})
        }).then(r => r.json()).then(data => {
            out.textContent = data.output || "لا يوجد ناتج.";
            out.style.color = data.status === 'success' ? '#00f3ff' : '#fca5a5';
        }).catch(() => { out.textContent = "خطأ في الاتصال بالسيرفر."; });
    };
    document.getElementById("clear-btn").onclick = function() {
        editor.setValue("");
        document.getElementById("output-console").textContent = "جاهز للتشغيل...";
    };
});
"""

def build():
    os.makedirs('app/routes', exist_ok=True)
    os.makedirs('app/templates/auth', exist_ok=True)
    os.makedirs('app/static/css', exist_ok=True)
    os.makedirs('app/static/js', exist_ok=True)
    
    with open('app/routes/main.py', 'w', encoding='utf-8') as f: f.write(main_py)
    with open('app/templates/base.html', 'w', encoding='utf-8') as f: f.write(base_html)
    with open('app/templates/index.html', 'w', encoding='utf-8') as f: f.write(index_html)
    with open('app/templates/dashboard.html', 'w', encoding='utf-8') as f: f.write(dashboard_html)
    with open('app/templates/learning_path.html', 'w', encoding='utf-8') as f: f.write(path_html)
    with open('app/templates/lesson.html', 'w', encoding='utf-8') as f: f.write(lesson_html)
    with open('app/templates/playground.html', 'w', encoding='utf-8') as f: f.write(playground_html)
    with open('app/templates/auth/login.html', 'w', encoding='utf-8') as f: f.write(login_html)
    with open('app/templates/auth/register.html', 'w', encoding='utf-8') as f: f.write(register_html)
    with open('app/static/css/style.css', 'w', encoding='utf-8') as f: f.write(css_code)
    with open('app/static/js/playground.js', 'w', encoding='utf-8') as f: f.write(js_code)
    
    print("✅ ALL SYSTEMS REBUILT SUCCESSFULLY! (UI + Routes + Logic)")

if __name__ == '__main__':
    build()
