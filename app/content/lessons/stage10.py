"""Stage 10: Switch."""

LESSONS = [
    {
        "number": 1,
        "title_ar": "جملة switch",
        "title_en": "The switch Statement",
        "body": {
            "explanation": [
                "جملة switch تقارن قيمة واحدة بعدة قيم ثابتة، وهي أوضح من سلسلة else if طويلة عندما تكون كل الحالات مقارنة بالتساوي.",
                "الصيغة: switch (التعبير) { case قيمة: ... break; default: ... }. تنتقل جملة switch إلى case المطابقة، وتوقفنا break عند نهايتها، وdefault تُنفَّذ إذا لم تطابق أي حالة.",
                "يجب أن يكون التعبير من نوع صحيح (int أو char أو enum وما شابهها)، فلا يصح مع double ولا مع string. وقيم case لا بد أن تكون ثوابت ومختلفة عن بعضها.",
            ],
            "terms": [
                ["switch", "جملة التبديل"], ["case", "حالة"], ["break", "إنهاء الحالة"],
                ["default", "الحالة الافتراضية"], ["Integral Type", "نوع صحيح"],
            ],
            "analogy": "مثل لوحة أزرار المصعد: تضغط رقم الطابق فينتقل إلى الطابق المطابق مباشرة، وإن ضغطت رقماً غير موجود لا يحدث شيء مناسب (default).",
            "examples": [
                {
                    "title": "اسم اليوم من رقمه",
                    "code": r'''#include<iostream>
using namespace std;
int main()
{
    int day = 3;
    switch (day)
    {
        case 1:
            cout << "Monday" << endl;
            break;
        case 2:
            cout << "Tuesday" << endl;
            break;
        case 3:
            cout << "Wednesday" << endl;
            break;
        default:
            cout << "Other day" << endl;
    }
    return 0;
}''',
                    "expect": "Wednesday",
                    "lines": [
                        ["switch (day)", "نقارن قيمة day بالحالات."],
                        ["case 3:", "المطابقة هنا لأن day تساوي 3."],
                        ["break;", "تُنهي switch فلا تستمر الحالات التالية."],
                        ["default:", "تُنفَّذ إذا لم تطابق أي حالة."],
                    ],
                    "output": "Wednesday",
                },
                {
                    "title": "آلة حاسبة بسيطة",
                    "code": r'''#include<iostream>
using namespace std;
int main()
{
    char op = '*';
    int a = 6, b = 3;
    switch (op)
    {
        case '+':
            cout << a + b << endl;
            break;
        case '-':
            cout << a - b << endl;
            break;
        case '*':
            cout << a * b << endl;
            break;
        case '/':
            cout << a / b << endl;
            break;
        default:
            cout << "Unknown" << endl;
    }
    return 0;
}''',
                    "expect": "18",
                    "lines": [
                        ["char op = '*';", "نستخدم char لأنه نوع صحيح مقبول في switch."],
                        ["case '*':", "المطابقة هنا فنضرب 6 * 3."],
                    ],
                    "output": "18",
                },
                {
                    "title": "خطأ: switch على نص",
                    "expect_error": True,
                    "code": r'''#include<iostream>
#include<string>
using namespace std;
int main()
{
    string s = "a";
    switch (s)
    {
        case "a":
            cout << "A" << endl;
            break;
    }
    return 0;
}''',
                    "lines": [
                        ["switch (s)", "خطأ ترجمة: النوع string غير مقبول في switch. استخدم if/else."],
                    ],
                    "output": "",
                },
            ],
            "mistakes": [
                "نسيان break فتستمر الحالات التالية.",
                "استخدام string أو double في switch.",
                "تكرار قيمة case نفسها.",
                "نسيان default مع إدخال غير متوقع.",
            ],
            "summary": [
                "switch تقارن تعبيراً صحيحاً بقيم ثابتة.",
                "break تنهي الحالة، وdefault للحالات الأخرى.",
                "لا تصلح مع النصوص والأعداد العشرية.",
            ],
            "review": [
                ["ما فائدة default؟", "تُنفَّذ عندما لا تطابق أي حالة."],
                ["هل تصح switch مع string؟", "لا."],
                ["ما فائدة break؟", "تمنع الاستمرار إلى الحالة التالية."],
            ],
        },
    },
    {
        "number": 2,
        "title_ar": "الاستمرار بين الحالات وتجميعها",
        "title_en": "Fall-through and Grouping Cases",
        "body": {
            "explanation": [
                "إذا غاب break بعد حالة فسيستمر التنفيذ إلى الحالة التالية دون فحصها، وهذا يسمى الاستمرار (Fall-through). وهو غالباً خطأ غير مقصود.",
                "لكن يمكن استغلاله عمداً لتجميع عدة حالات تشترك في تنفيذ واحد، بكتابة عدة case متتالية قبل الشيفرة المشتركة.",
                "لا تدعم switch المدى (مثل من 1 إلى 5)، فاستخدم if لذلك. وإن أردت تعريف متغير داخل case فاحصره بأقواس معقوصة { }.",
            ],
            "terms": [
                ["Fall-through", "الاستمرار بين الحالات"], ["Grouping Cases", "تجميع الحالات"],
                ["Vowel", "حرف علة"], ["Consonant", "حرف ساكن"],
            ],
            "analogy": "مثل أحجار الدومينو: إن لم يوجد حاجز (break) فسقوط حجر يُسقط ما بعده.",
            "examples": [
                {
                    "title": "نسيان break",
                    "code": r'''#include<iostream>
using namespace std;
int main()
{
    int x = 2;
    switch (x)
    {
        case 1:
            cout << "One" << endl;
        case 2:
            cout << "Two" << endl;
        case 3:
            cout << "Three" << endl;
            break;
        default:
            cout << "Other" << endl;
    }
    return 0;
}''',
                    "expect": "Two\nThree",
                    "lines": [
                        ["case 2:", "المطابقة هنا فتُطبع Two."],
                        ["(لا يوجد break)", "يستمر التنفيذ إلى case 3 فتُطبع Three."],
                        ["break;", "تنهي switch بعد Three."],
                    ],
                    "output": "Two\nThree",
                },
                {
                    "title": "تجميع حالات حروف العلة",
                    "code": r'''#include<iostream>
using namespace std;
int main()
{
    char c = 'e';
    switch (c)
    {
        case 'a':
        case 'e':
        case 'i':
        case 'o':
        case 'u':
            cout << "Vowel" << endl;
            break;
        default:
            cout << "Consonant" << endl;
    }
    return 0;
}''',
                    "expect": "Vowel",
                    "lines": [
                        ["case 'a': case 'e': ...", "حالات متتالية بلا شيفرة بينها تشترك في التنفيذ نفسه."],
                        ["cout << \"Vowel\"", "تُنفَّذ لأي حرف من الحالات الخمس."],
                    ],
                    "output": "Vowel",
                },
            ],
            "mistakes": [
                "ترك break عن غير قصد.",
                "محاولة كتابة case 1..5 للمدى.",
                "تعريف متغير داخل case دون أقواس معقوصة.",
                "الخلط بين الحروف الكبيرة والصغيرة في case.",
            ],
            "summary": [
                "غياب break يسبب الاستمرار إلى الحالة التالية.",
                "نجمّع الحالات المتشابهة بكتابة case متتالية.",
                "المدى يحتاج if وليس switch.",
            ],
            "review": [
                ["ماذا يحدث عند نسيان break؟", "يستمر التنفيذ في الحالة التالية."],
                ["كيف نجمّع حالتين في تنفيذ واحد؟", "نكتب case متتالية قبل الشيفرة المشتركة."],
                ["هل 'A' و'a' حالة واحدة؟", "لا، فهما حرفان مختلفان."],
            ],
        },
    },
]
