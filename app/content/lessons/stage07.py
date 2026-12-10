"""Stage 7: Data Types."""

LESSONS = [
    {
        "number": 1,
        "title_ar": "أنواع البيانات الأساسية",
        "title_en": "Basic Data Types",
        "body": {
            "explanation": [
                "نوع البيانات (Data Type) يحدد نوع القيمة التي يخزنها المتغير، وحجمها في الذاكرة، والعمليات المسموحة عليها. ولا بد من تحديد النوع عند تعريف أي متغير.",
                "الأنواع الأساسية: int للأعداد الصحيحة، وdouble وfloat للأعداد العشرية، وchar لحرف واحد، وbool للقيمة المنطقية true أو false، وstring للنصوص (وتحتاج الترويسة string).",
                "حجم النوع بالبايت قد يختلف حسب النظام والمترجم. على أغلب الأنظمة الحديثة ذات 64 بت: int وfloat بحجم 4 بايت، وdouble وlong long بحجم 8، وchar وbool بحجم 1. ونعرف الحجم الفعلي بالعامل sizeof.",
                "يتسع int عادةً لنحو ±2.1 مليار. وإذا تجاوزت القيمة هذا الحد حدث تجاوز (Overflow) ونتيجة غير صحيحة، فاستخدم long long للأعداد الأكبر.",
            ],
            "terms": [
                ["Data Type", "نوع البيانات"], ["int", "عدد صحيح"], ["double / float", "عدد عشري"],
                ["char", "حرف واحد"], ["bool", "قيمة منطقية"], ["string", "نص"],
                ["sizeof", "حجم النوع بالبايت"], ["Overflow", "تجاوز الحد"],
            ],
            "analogy": "أنواع البيانات مثل أنواع الأوعية: كوب للسوائل، وصندوق للأدوات، وعلبة للبيض. لكل وعاء حجم وشكل يناسب ما يوضع فيه.",
            "examples": [
                {
                    "title": "تعريف متغيرات من أنواع مختلفة",
                    "code": r'''#include<iostream>
#include<string>
using namespace std;
int main()
{
    int students = 30;
    double price = 12.5;
    char grade = 'A';
    bool passed = true;
    string name = "Sara";
    cout << name << " " << students << " " << price << " " << grade << " " << passed << endl;
    return 0;
}''',
                    "expect": "Sara 30 12.5 A 1",
                    "lines": [
                        ["int students = 30;", "عدد صحيح."],
                        ["double price = 12.5;", "عدد عشري."],
                        ["char grade = 'A';", "حرف واحد بين علامتي اقتباس مفردتين."],
                        ["bool passed = true;", "قيمة منطقية، وتُطبع 1 للصحيح و0 للخطأ."],
                        ['string name = "Sara";', "نص (يحتاج #include<string>)."],
                    ],
                    "output": "Sara 30 12.5 A 1",
                },
                {
                    "title": "معرفة حجم الأنواع بالبايت",
                    "code": r'''#include<iostream>
using namespace std;
int main()
{
    cout << "int: " << sizeof(int) << endl;
    cout << "double: " << sizeof(double) << endl;
    cout << "char: " << sizeof(char) << endl;
    cout << "bool: " << sizeof(bool) << endl;
    return 0;
}''',
                    "expect": "int: 4\ndouble: 8\nchar: 1\nbool: 1",
                    "lines": [
                        ["sizeof(int)", "تعيد حجم النوع int بالبايت."],
                        ["sizeof(double)", "تعيد حجم double بالبايت."],
                    ],
                    "output": "int: 4\ndouble: 8\nchar: 1\nbool: 1\n(القيم النموذجية على أغلب الأنظمة الحديثة)",
                },
            ],
            "mistakes": [
                "كتابة نص بين علامتي اقتباس مفردتين أو حرف بين مزدوجتين.",
                "تخزين عدد عشري في int فيضيع الكسر.",
                "استخدام string دون ضم الترويسة string.",
                "استخدام int لأعداد كبيرة جداً فيحدث تجاوز.",
            ],
            "summary": [
                "لكل متغير نوع يحدد قيمته وحجمه وعملياته.",
                "الأنواع الأساسية: int وdouble وchar وbool وstring.",
                "sizeof تعطينا حجم النوع على النظام الذي نعمل عليه.",
            ],
            "review": [
                ["أي نوع نستخدم لتخزين سعر مثل 12.75؟", "double (أو float)."],
                ["ما الفرق بين 'A' و \"A\"؟", "الأول حرف من نوع char، والثاني نص من نوع string."],
                ["ماذا يحدث عند تجاوز حد int؟", "يحدث تجاوز (Overflow) فتظهر نتيجة غير صحيحة."],
            ],
        },
    },
    {
        "number": 2,
        "title_ar": "الأعداد العشرية والتحويل بين الأنواع",
        "title_en": "Decimals and Type Conversion",
        "body": {
            "explanation": [
                "النوع double يخزن الأعداد العشرية بدقة أعلى (نحو 15 رقماً معنوياً)، وfloat بدقة أقل (نحو 7). نستخدم double غالباً.",
                "قسمة int على int تعطي int ويُهمل الكسر، فـ 7 / 2 = 3. لنحصل على ناتج عشري نحوّل أحد الطرفين بالتحويل الصريح: static_cast<double>(a) / b.",
                "عند إسناد عدد عشري إلى متغير int يُقطع الكسر ولا يُقرَّب: int x = 3.9; تعطي 3.",
                "للتحكم في عدد الأرقام بعد الفاصلة نضم الترويسة iomanip ونستخدم fixed مع setprecision(n)، فيظهر n رقماً بعد الفاصلة، ويُقرَّب الناتج المعروض.",
            ],
            "terms": [
                ["Type Casting", "تحويل النوع"], ["static_cast", "تحويل صريح"],
                ["Truncation", "قطع الكسر"], ["setprecision", "تحديد الدقة"],
                ["fixed", "عرض بعدد ثابت من المنازل العشرية"],
            ],
            "analogy": "تحويل 3.9 كيلو إلى int مثل قولك «وزنه 3 كيلو»: تقطع الكسر ولا تقرّبه. أما عرضه بمنزلتين فمثل قراءة الميزان إلى أقرب جزء من مئة.",
            "examples": [
                {
                    "title": "القسمة والتحويل",
                    "code": r'''#include<iostream>
using namespace std;
int main()
{
    int a = 7, b = 2;
    cout << a / b << endl;
    cout << static_cast<double>(a) / b << endl;
    int x = 3.9;
    cout << x << endl;
    return 0;
}''',
                    "expect": "3\n3.5\n3",
                    "lines": [
                        ["cout << a / b << endl;", "قسمة صحيحة فالناتج 3."],
                        ["static_cast<double>(a) / b", "نحوّل a إلى 7.0 فتصير القسمة عشرية: 3.5."],
                        ["int x = 3.9;", "يُقطع الكسر فتصبح قيمة x هي 3."],
                    ],
                    "output": "3\n3.5\n3",
                },
                {
                    "title": "التحكم في عدد المنازل العشرية",
                    "code": r'''#include<iostream>
#include<iomanip>
using namespace std;
int main()
{
    double pi = 3.14159265;
    cout << pi << endl;
    cout << fixed << setprecision(2) << pi << endl;
    cout << setprecision(4) << pi << endl;
    return 0;
}''',
                    "expect": "3.14159\n3.14\n3.1416",
                    "lines": [
                        ["cout << pi << endl;", "التنسيق الافتراضي يعرض نحو 6 أرقام معنوية: 3.14159."],
                        ["fixed << setprecision(2)", "منزلتان بعد الفاصلة: 3.14."],
                        ["setprecision(4)", "يبقى fixed فعّالاً فتظهر أربع منازل: 3.1416."],
                    ],
                    "output": "3.14159\n3.14\n3.1416",
                },
            ],
            "mistakes": [
                "توقع أن 7 / 2 تعطي 3.5 دون تحويل.",
                "كتابة static_cast<double>(a / b) فتتم القسمة الصحيحة قبل التحويل.",
                "نسيان ضم iomanip عند استخدام setprecision.",
                "توقع أن int x = 3.9 يعطي 4.",
            ],
            "summary": [
                "int / int تعطي int، ولتحصل على ناتج عشري حوّل أحد الطرفين.",
                "إسناد عشري إلى int يقطع الكسر.",
                "fixed وsetprecision تتحكمان في عرض المنازل العشرية.",
            ],
            "review": [
                ["ما ناتج 9 / 2 عند تخزين العددين في int؟", "4."],
                ["كيف نحصل على 4.5 من القسمة نفسها؟", "static_cast<double>(9) / 2."],
                ["ماذا تفعل setprecision(2) مع fixed؟", "تعرض منزلتين بعد الفاصلة العشرية."],
            ],
        },
    },
    {
        "number": 3,
        "title_ar": "الحروف والقيم المنطقية والنصوص",
        "title_en": "char, bool and string",
        "body": {
            "explanation": [
                "المتغير char يخزن حرفاً واحداً بين علامتي اقتباس مفردتين، وهو في الحقيقة عدد يمثل رمز الحرف (رمز ASCII). فالحرف 'A' رمزه 65، و'a' رمزه 97، و'0' رمزه 48.",
                "نستطيع إجراء عمليات حسابية على الحروف: 'A' + 1 تعطي العدد 66، وللحصول على الحرف B نكتب char(c + 1). وكتابة int(c) تعرض رمز الحرف.",
                "المتغير bool يحمل true أو false، وتُطبع 1 أو 0 افتراضياً. ولطباعتها كلمتين نكتب boolalpha قبلها.",
                "النوع string سلسلة من الحروف. نجمع النصوص بالعامل +، ونعرف الطول بـ length()، ونصل إلى حرف بفهرسه s[0] (الترقيم يبدأ من 0). لكن لا يجوز جمع نصين ثابتين مباشرة مثل \"a\" + \"b\".",
            ],
            "terms": [
                ["ASCII Code", "رمز الحرف"], ["boolalpha", "طباعة true/false"],
                ["length()", "طول النص"], ["Index", "الفهرس"], ["Concatenation", "دمج النصوص"],
            ],
            "analogy": "النص مثل قطار عربات: كل عربة حرف، ورقم العربة (الفهرس) يبدأ من الصفر، وطول القطار هو عدد العربات.",
            "examples": [
                {
                    "title": "رمز الحرف والتحويل",
                    "code": r'''#include<iostream>
using namespace std;
int main()
{
    char c = 'A';
    cout << c << " " << int(c) << endl;
    cout << char(c + 1) << endl;
    return 0;
}''',
                    "expect": "A 65\nB",
                    "lines": [
                        ["int(c)", "يعرض رمز الحرف A وهو 65."],
                        ["char(c + 1)", "يحوّل 66 إلى حرف فيظهر B."],
                    ],
                    "output": "A 65\nB",
                },
                {
                    "title": "النصوص والقيم المنطقية",
                    "code": r'''#include<iostream>
#include<string>
using namespace std;
int main()
{
    string first = "Hello";
    string second = "World";
    string full = first + " " + second;
    cout << full << endl;
    cout << full.length() << endl;
    cout << full[0] << endl;
    bool longName = (full.length() > 5);
    cout << boolalpha << longName << endl;
    return 0;
}''',
                    "expect": "Hello World\n11\nH\ntrue",
                    "lines": [
                        ['first + " " + second', "دمج النصين مع مسافة بينهما."],
                        ["full.length()", "عدد الحروف شاملة المسافة: 11."],
                        ["full[0]", "الحرف الأول (الفهرس 0)."],
                        ["boolalpha", "تطبع true بدل 1."],
                    ],
                    "output": "Hello World\n11\nH\ntrue",
                },
                {
                    "title": "خطأ: جمع نصين ثابتين",
                    "expect_error": True,
                    "code": r'''#include<iostream>
#include<string>
using namespace std;
int main()
{
    string s = "Hello" + "World";
    cout << s << endl;
    return 0;
}''',
                    "lines": [
                        ['"Hello" + "World"', "خطأ ترجمة: لا يمكن جمع نصين ثابتين. اجعل أحدهما string أولاً."],
                    ],
                    "output": "",
                },
            ],
            "mistakes": [
                "الخلط بين 'A' و \"A\".",
                "نسيان أن فهرس أول حرف هو 0.",
                "جمع نصين ثابتين مباشرة بالعامل +.",
                "التفاجؤ بأن bool تُطبع 1 أو 0 دون boolalpha.",
            ],
            "summary": [
                "char حرف واحد يمثله رمز عددي.",
                "bool يطبع 1 أو 0، وboolalpha تطبعه كلمة.",
                "string تدعم الدمج بـ + وlength() والفهرسة من 0.",
            ],
            "review": [
                ["ما رمز الحرف 'A'؟", "65."],
                ["ما فهرس أول حرف في النص؟", "0."],
                ["كيف نطبع قيمة bool كلمة؟", "بكتابة boolalpha قبل طباعتها."],
            ],
        },
    },
]
