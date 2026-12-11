from flask import Blueprint, render_template, redirect

bp = Blueprint('main', __name__)

@bp.route('/')
def home():
    # شاشة الترحيب
    return render_template('index.html')

@bp.route('/dashboard')
def dashboard():
    # عند الدخول، نوجهه فوراً لأكاديمية C++ (أول وحدة تعليمية)
    return redirect('/cpp-basics')
