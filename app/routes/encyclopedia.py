from flask import Blueprint, render_template

bp = Blueprint('encyclopedia', __name__)

@bp.route('/encyclopedia')
def index():
    categories = [
        {
            "title": "أساسيات اللغة",
            "icon": "🧱",
            "items": [
                {"term": "#include", "type": "معالج مسبق", "desc": "توجيه للمترجم لإضافة مكتبة خارجية مثل iostream."},
                {"term": "int main()", "type": "دالة", "desc": "نقطة البداية لكل برنامج C++."},
                {"term": "return 0;", "type": "تعليمة", "desc": "تُنهي البرنامج وتخبر النظام أنه انتهى بنجاح."}
            ]
        },
        {
            "title": "أنواع البيانات",
            "icon": "📦",
            "items": [
                {"term": "int", "type": "عدد صحيح", "desc": "يخزن الأعداد الصحيحة مثل 5, -10."},
                {"term": "float", "type": "عدد عشري", "desc": "يخزن الأعداد العشرية مثل 3.14."},
                {"term": "string", "type": "نص", "desc": "يخزن الكلمات والنصوص مثل \"Ali\"."},
                {"term": "bool", "type": "منطقي", "desc": "يخزن true أو false فقط."}
            ]
        }
    ]
    return render_template('encyclopedia_new.html', categories=categories)
