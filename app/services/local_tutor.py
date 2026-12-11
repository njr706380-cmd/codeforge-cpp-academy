import json
import os

def load_lesson(lesson_id):
    filepath = f"content/lessons/lesson_0{lesson_id}.json"
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def get_tutor_response(lesson_data, current_step_id, user_answer_index):
    """
    تقوم هذه الدالة بفحص إجابة الطالب وإرجاع الرد المناسب
    """
    steps = lesson_data["steps"]
    
    # البحث عن الخطوة الحالية
    current_step = next((s for s in steps if s["id"] == current_step_id), None)
    if not current_step:
        return {"message": "حدث خطأ في مسار الدرس.", "next_step": current_step_id}

    # فحص الإجابة
    if user_answer_index is not None:
        if user_answer_index == current_step["correct_answer"]:
            # إجابة صحيحة
            next_step_id = current_step_id + 1
            next_step = next((s for s in steps if s["id"] == next_step_id), None)
            
            if next_step:
                return {
                    "message": "✅ إجابة صحيحة!\n\n" + next_step["explanation"],
                    "next_step": next_step_id,
                    "options": next_step.get("options"),
                    "type": "success"
                }
            else:
                return {
                    "message": "🎉 مبروك! لقد أتممت هذا الدرس بالكامل.",
                    "next_step": current_step_id,
                    "options": None,
                    "type": "completed"
                }
        else:
            # إجابة خاطئة
            feedback = current_step["error_feedback"].get(str(user_answer_index), "إجابة غير صحيحة. حاول مرة أخرى.")
            return {
                "message": "❌ " + feedback,
                "next_step": current_step_id,
                "options": current_step.get("options"),
                "type": "error"
            }
    
    # إذا كانت هذه أول مرة تفتح فيها الدرس (لا توجد إجابة)
    return {
        "message": current_step["explanation"],
        "next_step": current_step_id,
        "options": current_step.get("options"),
        "type": "explanation"
    }
