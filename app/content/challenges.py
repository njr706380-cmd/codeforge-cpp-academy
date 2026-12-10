"""Coding challenges graded by really compiling and running the student's code."""

_HEAD = "#include<iostream>\nusing namespace std;\nint main()\n{\n"
_TAIL = "    return 0;\n}\n"


def _starter(body="    // write your code here\n\n"):
    return _HEAD + body + _TAIL


CHALLENGES = [
    {"stage": 2, "lesson": 4, "title": "اطبع Hello, World!",
     "prompt": "اكتب برنامجاً يطبع الجملة التالية بالضبط (بحالة الأحرف نفسها وبالفاصلة وعلامة التعجب).",
     "starter": _starter(),
     "tests": [{"stdin": "", "expected": "Hello, World!"}]},
    {"stage": 3, "lesson": 1, "title": "سطران متتاليان",
     "prompt": "اطبع السطرين التاليين، كل جملة في سطر مستقل.",
     "starter": _starter(),
     "tests": [{"stdin": "", "expected": "I am a programmer\nI love C++"}]},
    {"stage": 4, "lesson": 1, "title": "ثلاث كلمات",
     "prompt": "اطبع الكلمات Code ثم Run ثم Learn، كل كلمة في سطر مستقل.",
     "starter": _starter(),
     "tests": [{"stdin": "", "expected": "Code\nRun\nLearn"}]},
    {"stage": 4, "lesson": 2, "title": "علامة الاقتباس والمسار",
     "prompt": "اطبع السطرين التاليين بالضبط، وفيهما علامتا اقتباس وشرطة مائلة عكسية واحدة.",
     "starter": _starter(),
     "tests": [{"stdin": "", "expected": 'He said "Hi"\nC:\\Users'}]},
    {"stage": 4, "lesson": 3, "title": "ناتج تعبير حسابي",
     "prompt": "اطبع النص Result = ثم ناتج التعبير 12 * 3 + 4 بحيث يكون الناتج السطر: Result = 40. احسبه بالتعبير ولا تكتب 40 مباشرة.",
     "starter": _starter(),
     "tests": [{"stdin": "", "expected": "Result = 40"}]},
    {"stage": 5, "lesson": 1, "title": "ضعف العدد",
     "prompt": "اقرأ عدداً صحيحاً من المستخدم واطبع ضعفه (حاصل ضربه في 2) وحده دون أي نص آخر.",
     "starter": _starter("    int n;\n    // read n and print its double\n\n"),
     "tests": [{"stdin": "7", "expected": "14"},
               {"stdin": "-3", "expected": "-6"},
               {"stdin": "0", "expected": "0"}]},
    {"stage": 5, "lesson": 2, "title": "مجموع عددين",
     "prompt": "اقرأ عددين صحيحين واطبع مجموعهما وحده دون أي نص آخر.",
     "starter": _starter("    int a, b;\n    // read a and b, then print their sum\n\n"),
     "tests": [{"stdin": "4 6", "expected": "10"},
               {"stdin": "-5 12", "expected": "7"},
               {"stdin": "100 200", "expected": "300"}]},
    {"stage": 5, "lesson": 3, "title": "التحية باسم المستخدم",
     "prompt": "اقرأ كلمة واحدة (اسماً) واطبع Hello ثم مسافة ثم الاسم، مثل: Hello Sara. لا تطبع أي رسالة طلب إدخال.",
     "starter": ("#include<iostream>\n#include<string>\nusing namespace std;\nint main()\n{\n"
                 "    string name;\n    // read name and print the greeting\n\n" + _TAIL),
     "tests": [{"stdin": "Sara", "expected": "Hello Sara"},
               {"stdin": "Omar", "expected": "Hello Omar"}]},
    {"stage": 6, "lesson": 2, "title": "تبديل قيمتين",
     "prompt": "اقرأ عددين صحيحين a ثم b، ثم بدّل قيمتيهما باستخدام متغير مؤقت، واطبع القيمتين بعد التبديل مفصولتين بمسافة (الأولى ثم الثانية).",
     "starter": _starter("    int a, b, temp;\n    // read a and b, swap them, print them\n\n"),
     "tests": [{"stdin": "3 8", "expected": "8 3"},
               {"stdin": "10 -2", "expected": "-2 10"}]},
]

from app.content.challenges_more import MORE  # noqa: E402

CHALLENGES.extend(MORE)
CHALLENGE_INDEX = {(c["stage"], c["lesson"], c["title"]): c for c in CHALLENGES}
