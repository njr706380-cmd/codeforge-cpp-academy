# -*- coding: utf-8 -*-
from app import create_app, db
from app.models import Stage, Lesson

app = create_app()

def seed_data():
    with app.app_context():
        db.drop_all()
        db.create_all()

        stage1 = Stage(
            title_ar="مقد؅ة في للغة C++",
            title_en="Introduction to C++",
            description="تعرف على أساسيات البرمجة وبداية الرحلة مع لغة C++.",
            order=1
        )
        db.session.add(stage1)
        db.session.commit()

        lesson1 = Lesson(
            stage_id=stage1.id,
            title_ar="مرحبا بالعالم (Hello World)",
            title_en="Hello World",
            order=1,
            content="""
            <p>في هذا الدرس ، سنكتب أول برنامج لنا بليع ة C++. البرامج سيقوم بطباعة جملة "Hello, World!" على الشاشة.</p>
            <h3>المصطلحات المهمة:</h3>
            <ul>
                <li><code>#include &lt;iostream&gt;</code>: لاستدهاءإ مدتبة الإدخال والإخراج.</li>
                <li><code>using namespace std;</code>: لاستخدام مساحة الأسماإ القياسية.</li>
                <li><code>int main()</code>: نقطة بداية تنفيذ البرنامح.</li>
                <li><code>cout</code>: تستخدم لطباعة النصوص على الشاشة.</li>
            </ul>
            <h3>مثال برامجي</h3>
            <pre>
#include &lt:iostream&gt;
using namespace std;

int main() {
    cout &lt;&lt; "Hello, World!" &lt;&lt; endl;
    return 0;
}
            </pre>
            <h3>شرح الكود:</h3>
            <p>السطر <code>cout &lt;&lt; "Hello, World!" &lt;&lt; endl;</code> يطبع النص الموجود بين علامات التنسيص. <code>endl</code> تعني النزول لسطر جديد.</p>
            """
        )
        
        lesson2 = Lesson(
            stage_id=stage1.id,
            title_ar="المتغيرات (Variables)",
            title_en="Variables",
            order=2,
            content="""
            <p>المتقلذات هي أماكن في الذاكرة تُستخدم لمخزين القصامات. في لٺت C++, يجب تحديد نوع القصامات قبل تسمية المتغير.</p>
            <h3>المصطلحات المهمة:</h3>
            <ul>
                <li><code>int</code>: لممثيل الأعداد الصحيحة (مثل 5, -10).</li>
                <li><code>double</code> أو <code>float</code>: للأعداد العرشية (مثل 3.14).</li>
                <li><code>string</code>: للنصوص.</li>
            </ul>
            <h3>مثال برامجي</h3>
            <pre>
#include &lt:iostream&gt;
#include &lt;string&gt;
using namespace std;

int main() {
    int age = 20;
    string name = "Ahmed";
    
    cout &lt;&lt; "Name: " &lt;&lt; name &lt;&lt; endl;
    cout &lt;&lt; "Age: " &lt;&lt; age &lt;&lt; endl;
    
    return 0;
}
            </pre>
            """
        )

        db.session.add(lesson1)
        db.session.add(lesson2)
        db.session.commit()
        print("Database seeded with Stage 1 and 2 Lessons!")

if __name__ == '__main__':
    seed_data()