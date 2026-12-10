import os

# --- 1. CSS FILE (Advanced Glassmorphism Theme) ---
css_code = """
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800&family=Fira+Code&display=swap');

:root {
    --bg-dark: #050914;
    --bg-card: rgba(16, 25, 43, 0.6);
    --accent-cyan: #00f3ff;
    --accent-pink: #ff007f;
    --text-main: #f8fafc;
    --text-muted: #94a3b8;
    --glass-border: rgba(0, 243, 255, 0.2);
}

* { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Cairo', sans-serif; }
body {
    background-color: var(--bg-dark);
    background-image: radial-gradient(circle at 10% 20%, rgba(0, 243, 255, 0.05) 0%, transparent 40%),
                      radial-gradient(circle at 90% 80%, rgba(255, 0, 127, 0.05) 0%, transparent 40%);
    color: var(--text-main);
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

/* Navbar */
.navbar {
    background: rgba(5, 9, 20, 0.8);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    padding: 1rem 2rem;
    display: flex; justify-content: space-between; align-items: center;
    border-bottom: 1px solid var(--glass-border);
    position: sticky; top: 0; z-index: 1000;
    box-shadow: 0 4px 30px rgba(0, 0, 0, 0.5);
}
.navbar .logo a {
    color: var(--accent-cyan); font-size: 1.8rem; font-weight: 800; text-decoration: none;
    letter-spacing: 2px; text-shadow: 0 0 10px rgba(0, 243, 255, 0.5);
}
.nav-links { display: flex; gap: 15px; flex-wrap: wrap; }
.nav-links a {
    color: var(--text-main); text-decoration: none; font-weight: 600;
    padding: 8px 16px; border-radius: 8px; transition: all 0.3s ease;
}
.nav-links a:hover { color: var(--accent-pink); background: rgba(255, 0, 127, 0.1); box-shadow: 0 0 15px rgba(255, 0, 127, 0.3); }
.btn-logout { color: var(--accent-pink) !important; }

/* Container */
.container { max-width: 900px; margin: 2rem auto; padding: 0 1rem; width: 100%; flex: 1; }

/* Cards & Glassmorphism */
.glass-panel {
    background: var(--bg-card);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid var(--glass-border);
    border-radius: 20px;
    padding: 2rem;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    margin-bottom: 1.5rem;
}

/* Hero & Headers */
.hero { text-align: center; padding: 4rem 1rem; }
.hero h1 { color: var(--accent-cyan); font-size: 3.5rem; margin-bottom: 0.5rem; text-shadow: 0 0 20px rgba(0, 243, 255, 0.4); }
.hero h2 { color: var(--accent-pink); font-size: 1.8rem; margin-bottom: 1rem; }
.hero p { color: var(--text-muted); font-size: 1.1rem; direction: ltr; margin-bottom: 2rem; }

/* Buttons */
.btn {
    padding: 1rem 2rem; border-radius: 12px; text-decoration: none; font-weight: 800;
    transition: all 0.3s ease; border: none; cursor: pointer; display: inline-block;
    text-align: center; font-size: 1rem; letter-spacing: 0.5px;
}
.btn-primary {
    background: linear-gradient(135deg, var(--accent-cyan), #0077ff); color: #000;
    box-shadow: 0 0 20px rgba(0, 243, 255, 0.4);
}
.btn-primary:hover { transform: translateY(-3px); box-shadow: 0 0 30px rgba(0, 243, 255, 0.7); }
.btn-secondary {
    background: transparent; color: var(--accent-pink); border: 2px solid var(--accent-pink);
}
.btn-secondary:hover { background: var(--accent-pink); color: #000; box-shadow: 0 0 25px rgba(255, 0, 127, 0.5); }
.action-buttons { display: flex; flex-direction: column; gap: 15px; align-items: center; }

/* Forms */
.form-group { margin-bottom: 1.5rem; }
.form-group label { display: block; margin-bottom: 0.5rem; color: var(--accent-cyan); font-weight: 600; }
.form-group input {
    width: 100%; padding: 1rem; border-radius: 10px;
    border: 1px solid rgba(255, 255, 255, 0.1); background: rgba(0, 0, 0, 0.3);
    color: var(--text-main); font-size: 1rem; transition: all 0.3s;
}
.form-group input:focus { outline: none; border-color: var(--accent-cyan); box-shadow: 0 0 15px rgba(0, 243, 255, 0.2); }

/* Dashboard Elements */
.stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; margin-bottom: 2rem; }
.stat-card { text-align: center; padding: 1.5rem; }
.stat-card h3 { color: var(--text-muted); font-size: 1rem; margin-bottom: 0.5rem; }
.stat-card .value { color: var(--accent-cyan); font-size: 2.5rem; font-weight: 800; text-shadow: 0 0 10px rgba(0, 243, 255, 0.3); }
.progress-bar { width: 100%; background: rgba(255, 255, 255, 0.1); height: 12px; border-radius: 6px; overflow: hidden; margin-top: 10px; }
.progress { height: 100%; background: linear-gradient(90deg, var(--accent-cyan), var(--accent-pink)); }

/* Learning Path */
.stage-card { margin-bottom: 2rem; padding: 0; overflow: hidden; }
.stage-header { background: rgba(0, 243, 255, 0.1); padding: 1.5rem; border-bottom: 1px solid var(--glass-border); }
.stage-header h3 { color: var(--accent-cyan); font-size: 1.3rem; }
.stage-header span { color: var(--accent-pink); font-size: 0.9rem; direction: ltr; display: block; }
.lesson-item { display: flex; justify-content: space-between; align-items: center; padding: 1.2rem 1.5rem; border-bottom: 1px solid rgba(255, 255, 255, 0.05); }
.lesson-item:last-child { border-bottom: none; }
.lesson-item.completed { background: rgba(0, 243, 255, 0.05); border-right: 4px solid var(--accent-cyan); }
.lesson-info strong { display: block; font-size: 1.1rem; color: var(--text-main); }
.lesson-info small { color: var(--text-muted); direction: ltr; display: block; font-size: 0.8rem; }
.lesson-item .btn { padding: 0.5rem 1rem; font-size: 0.9rem; }

/* Lesson Content */
.lesson-header h1 { color: var(--accent-cyan); font-size: 2rem; }
.lesson-header h2 { color: var(--accent-pink); font-size: 1.2rem; direction: ltr; margin-bottom: 1.5rem; }
.lesson-content h3 { color: var(--accent-cyan); margin: 1.5rem 0 1rem 0; }
.lesson-content p { color: var(--text-main); line-height: 1.8; margin-bottom: 1rem; }
.lesson-content pre {
    background: #000; padding: 1.5rem; border-radius: 12px; direction: ltr; text-align: left;
    font-family: 'Fira Code', monospace; color: var(--accent-cyan); overflow-x: auto;
    border: 1px solid rgba(0, 243, 255, 0.2); margin-bottom: 1rem; font-size: 0.95rem;
}

/* Playground */
.playground-header { display: flex; flex-direction: column; gap: 1rem; margin-bottom: 1.5rem; }
.editor-container { border-radius: 12px; overflow: hidden; border: 1px solid var(--glass-border); }
.CodeMirror { height: 400px !important; font-family: 'Fira Code', monospace; font-size: 14px; }
.output-container { background: #000; border-radius: 12px; margin-top: 1rem; border: 1px solid rgba(255, 0, 127, 0.3); overflow: hidden; }
.output-header { background: rgba(255, 0, 127, 0.1); padding: 0.8rem; color: var(--accent-pink); font-weight: bold; }
.console-output { padding: 1.5rem; color: var(--text-main); font-family: monospace; margin: 0; direction: ltr; text-align: left; white-space: pre-wrap; }

/* Alerts */
.alert { padding: 1rem; border-radius: 10px; margin-bottom: 1.5rem; text-align: center; font-weight: bold; backdrop-filter: blur(10px); }
.alert-error { background: rgba(239, 68, 68, 0.2); border: 1px solid #ef4444; color: #fca5a5; }
.alert-success { background: rgba(0, 243, 255, 0.2); border: 1px solid var(--accent-cyan); color: #a5f3fc; }

@media (max-width: 600px) {
    .navbar { flex-direction: column; gap: 15px; }
    .hero h1 { font-size: 2.5rem; }
    .lesson-item { flex-direction: column; gap: 10px; align-items: flex-start; }
    .lesson-item .btn { width: 100%; }
}
"""

# --- 2. HTML FILES ---
base_html = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CODEFORGE - C++ Academy</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
</head>
<body>
    <nav class="navbar">
        <div class="logo"><a href="{{ url_for('main.home') }}">CODEFORGE</a></div>
        <div class="nav-links">
            {% if current_user.is_authenticated %}
                <a href="{{ url_for('main.dashboard') }}">لوحة التحكم</a>
                <a href="{{ url_for('main.learning_path') }}">مسار التعلم</a>
                <a href="{{ url_for('main.playground') }}">المحرر</a>
                <a href="{{ url_for('auth.logout') }}" class="btn-logout">تسجيل خروج</a>
            {% else %}
                <a href="{{ url_for('auth.login') }}">تسجيل الدخول</a>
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
</html>
"""

index_html = """{% extends "base.html" %}
{% block content %}
<div class="hero">
    <h1>CODEFORGE</h1>
    <h2>C++ ACADEMY</h2>
    <p>Learn the Logic. Write the Code. Build Your Future.</p>
    <div class="action-buttons">
        <a href="{{ url_for('auth.register') }}" class="btn btn-primary">ابدأ رحلة التعلم الآن</a>
        <a href="{{ url_for('auth.login') }}" class="btn btn-secondary">لدي حساب بالفعل</a>
    </div>
</div>
{% endblock %}
"""

login_html = """{% extends "base.html" %}
{% block content %}
<div class="glass-panel" style="max-width: 450px; margin: 2rem auto;">
    <h2 style="color: var(--accent-pink); text-align: center; margin-bottom: 2rem;">تسجيل الدخول</h2>
    <form method="POST" action="">
        <div class="form-group">
            <label>اسم المستخدم</label>
            <input type="text" name="username" placeholder="أدخل اسم المستخدم" required>
        </div>
        <div class="form-group">
            <label>كلمة المرور</label>
            <input type="password" name="password" placeholder="أدخل كلمة المرور" required>
        </div>
        <button type="submit" class="btn btn-primary" style="width: 100%;">دخول</button>
    </form>
    <p style="text-align: center; margin-top: 1.5rem; color: var(--text-muted);">ليس لديك حساب؟ <a href="{{ url_for('auth.register') }}" style="color: var(--accent-cyan);">سجل الآن</a></p>
</div>
{% endblock %}
"""

register_html = """{% extends "base.html" %}
{% block content %}
<div class="glass-panel" style="max-width: 450px; margin: 2rem auto;">
    <h2 style="color: var(--accent-cyan); text-align: center; margin-bottom: 2rem;">إنشاء حساب جديد</h2>
    <form method="POST" action="">
        <div class="form-group">
            <label>اسم المستخدم</label>
            <input type="text" name="username" placeholder="اختر اسم مستخدم فريد" required>
        </div>
        <div class="form-group">
            <label>كلمة المرور</label>
            <input type="password" name="password" placeholder="اختر كلمة مرور قوية" required>
        </div>
        <button type="submit" class="btn btn-primary" style="width: 100%;">إنشاء الحساب</button>
    </form>
    <p style="text-align: center; margin-top: 1.5rem; color: var(--text-muted);">لديك حساب؟ <a href="{{ url_for('auth.login') }}" style="color: var(--accent-pink);">سجل الدخول</a></p>
</div>
{% endblock %}
"""

dashboard_html = """{% extends "base.html" %}
{% block content %}
<div style="margin-bottom: 2rem;">
    <h1 style="color: var(--accent-cyan);">مرحباً، {{ current_user.username }} 👋</h1>
    <p style="color: var(--text-muted);">جاهز لكتابة الكود اليوم؟</p>
</div>

<div class="stat-grid">
    <div class="glass-panel stat-card">
        <h3>نسبة التقدم</h3>
        <div class="value">{{ current_user.progress }}%</div>
        <div class="progress-bar">
            <div class="progress" style="width: {{ current_user.progress }}%;"></div>
        </div>
    </div>
    <div class="glass-panel stat-card">
        <h3>الدروس المكتملة</h3>
        <div class="value">{{ current_user.lesson_progress|selectattr('completed')|list|length }}</div>
    </div>
</div>

<div class="glass-panel">
    <h3 style="color: var(--accent-pink); margin-bottom: 1rem;">ماذا تريد أن تفعل الآن؟</h3>
    <div style="display: flex; gap: 10px; flex-wrap: wrap;">
        <a href="{{ url_for('main.learning_path') }}" class="btn btn-primary">متابعة المسار</a>
        <a href="{{ url_for('main.playground') }}" class="btn btn-secondary">فتح محرر الأكواد</a>
    </div>
</div>
{% endblock %}
"""

path_html = """{% extends "base.html" %}
{% block content %}
<div style="text-align: center; margin-bottom: 2rem;">
    <h1 style="color: var(--accent-cyan);">مسار التعلم</h1>
    <p style="color: var(--text-muted);">أكمل الدروس بالترتيب لفتح المراحل التالية</p>
</div>

{% for stage in stages %}
<div class="glass-panel stage-card">
    <div class="stage-header">
        <h3>المرحلة {{ stage.order }}: {{ stage.title_ar }}</h3>
        <span>{{ stage.title_en }}</span>
    </div>
    <ul style="list-style: none; padding: 0;">
        {% for lesson in stage.lessons %}
        <li class="lesson-item {% if lesson.id in completed_lessons %}completed{% endif %}">
            <div class="lesson-info">
                <strong>
                    {% if lesson.id in completed_lessons %} ✅ {% else %} 🔒 {% endif %}
                    {{ lesson.title_ar }}
                </strong>
                <small>{{ lesson.title_en }}</small>
            </div>
            <a href="{{ url_for('main.view_lesson', lesson_id=lesson.id) }}" class="btn btn-primary">دخول</a>
        </li>
        {% endfor %}
    </ul>
</div>
{% endfor %}
{% endblock %}
"""

lesson_html = """{% extends "base.html" %}
{% block content %}
<a href="{{ url_for('main.learning_path') }}" style="color: var(--accent-cyan); text-decoration: none; display: inline-block; margin-bottom: 1rem; font-weight: bold;">← العودة للمسار</a>

<div class="glass-panel">
    <div class="lesson-header">
        <h1>{{ lesson.title_ar }}</h1>
        <h2>{{ lesson.title_en }}</h2>
    </div>
    
    <div class="lesson-content">
        {{ lesson.content | safe }}
    </div>
    
    <div style="text-align: center; margin-top: 2rem; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 2rem;">
        {% if not is_completed %}
        <form method="POST" action="{{ url_for('main.complete_lesson', lesson_id=lesson.id) }}">
            <button type="submit" class="btn btn-primary" style="width: 100%; max-width: 300px;">إتمام الدرس والانتقال للتطبيق</button>
        </form>
        {% else %}
        <div class="alert alert-success">🎉 لقد أكملت هذا الدرس مسبقاً!</div>
        {% endif %}
    </div>
</div>
{% endblock %}
"""

playground_html = """{% extends "base.html" %}
{% block content %}
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/codemirror.min.css">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/theme/dracula.min.css">

<div class="glass-panel">
    <div class="playground-header">
        <h1 style="color: var(--accent-cyan); margin: 0;">Code Playground <span style="background: var(--accent-pink); color: #000; padding: 2px 8px; border-radius: 4px; font-size: 0.8rem;">C++</span></h1>
        <div style="display: flex; gap: 10px; width: 100%; flex-wrap: wrap;">
            <button id="run-btn" class="btn btn-primary" style="flex: 1;">▶ تشغيل الكود</button>
            <button id="clear-btn" class="btn btn-secondary" style="flex: 1;">مسح</button>
        </div>
    </div>
    <div class="editor-container">
        <textarea id="code-editor"></textarea>
    </div>
    <div class="output-container">
        <div class="output-header">Terminal Output</div>
        <pre id="output-console" class="console-output">Output will appear here...</pre>
    </div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/codemirror.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.13/mode/clike/clike.min.js"></script>
<script src="{{ url_for('static', filename='js/playground.js') }}"></script>
{% endblock %}
"""

# --- 3. Write Files ---
def build_files():
    os.makedirs('app/templates/auth', exist_ok=True)
    os.makedirs('app/static/css', exist_ok=True)
    
    with open('app/static/css/style.css', 'w', encoding='utf-8') as f:
        f.write(css_code)
        
    with open('app/templates/base.html', 'w', encoding='utf-8') as f:
        f.write(base_html)
    with open('app/templates/index.html', 'w', encoding='utf-8') as f:
        f.write(index_html)
    with open('app/templates/dashboard.html', 'w', encoding='utf-8') as f:
        f.write(dashboard_html)
    with open('app/templates/learning_path.html', 'w', encoding='utf-8') as f:
        f.write(path_html)
    with open('app/templates/lesson.html', 'w', encoding='utf-8') as f:
        f.write(lesson_html)
    with open('app/templates/playground.html', 'w', encoding='utf-8') as f:
        f.write(playground_html)
        
    with open('app/templates/auth/login.html', 'w', encoding='utf-8') as f:
        f.write(login_html)
    with open('app/templates/auth/register.html', 'w', encoding='utf-8') as f:
        f.write(register_html)

    print("✅ All UI files generated successfully with the new Glassmorphism Theme!")

if __name__ == '__main__':
    build_files()
