from flask import Blueprint, render_template, jsonify, g, redirect
from app.core.database import db_session
from app.models import StudentProfile

bp = Blueprint('profile', __name__)

@bp.route('/my-profile')
def view_profile():
    # التحقق من تسجيل الدخول باستخدام النظام القديم (g.user)
    if not hasattr(g, 'user') or not g.user:
        return redirect('/login')
    
    user_id = g.user.id
    
    profile = db_session.query(StudentProfile).filter_by(user_id=user_id).first()
    if not profile:
        profile = StudentProfile(
            user_id=user_id, xp=150, code_level=45, independence_level=80, 
            total_hints_used=5, time_spent_minutes=120, 
            weak_concepts="الشروط (Conditions),المتغيرات (Variables)", 
            completed_lessons=3
        )
        db_session.add(profile)
        db_session.commit()

    weak_list = profile.weak_concepts.split(',') if profile.weak_concepts else []
    recommendations = []
    
    if "الشروط" in str(weak_list):
        recommendations.append({
            "title": "تثبيت الشروط (Conditions)",
            "desc": "لاحظنا أخطاء متكررة في الشروط. اذهب لمختبر التشخيص.",
            "link": "/error_diagnosis/1",
            "color": "#FF536B",
            "icon": "🩺"
        })
    if "المتغيرات" in str(weak_list) or profile.code_level < 50:
        recommendations.append({
            "title": "مراجعة المتغيرات والذاكرة",
            "desc": "مستوى إتقان الكود لديك يحتاج لتعزيز. ابدأ بنواة الذاكرة.",
            "link": "/memory_core/1",
            "color": "#FFB020",
            "icon": "🧠"
        })
    
    if profile.code_level < 50:
        recommendations.append({
            "title": "🚫 لا تتقدم للمستوى التالي",
            "desc": "مستوى كتابة الكود لديك أقل من المطلوب. يجب إكمال المسار التدريجي أولاً.",
            "link": "/progressive/1",
            "color": "#FF536B",
            "icon": "🛑"
        })
    else:
        recommendations.append({
            "title": "أنت جاهز للتقدم",
            "desc": "مستوى الكود ممتاز. يمكنك الانتقال لدرس الشروط.",
            "link": "/interactive/3",
            "color": "#35E6A5",
            "icon": "🚀"
        })

    # نمرر g.user إلى القالب باسم user
    return render_template('profile.html', profile=profile, recommendations=recommendations, user=g.user)

@bp.route('/api/log_hint', methods=['POST'])
def log_hint():
    if not hasattr(g, 'user') or not g.user:
        return jsonify({"status": "error", "message": "Not logged in"}), 401
        
    user_id = g.user.id
    profile = db_session.query(StudentProfile).filter_by(user_id=user_id).first()
    if profile:
        profile.total_hints_used += 1
        profile.independence_level = max(0, profile.independence_level - 5)
        db_session.commit()
    return jsonify({"status": "success"})
