"""More coding challenges, plus reference solutions used by tests."""


def _prog(body, extra=""):
    return ("#include<iostream>\n" + extra + "using namespace std;\nint main()\n{\n"
            + body + "    return 0;\n}\n")


OLD_SOLUTIONS = {
    "اطبع Hello, World!": _prog('''    cout << "Hello, World!" << endl;
'''),
    "سطران متتاليان": _prog('''    cout << "I am a programmer" << endl;
    cout << "I love C++" << endl;
'''),
    "ثلاث كلمات": _prog('''    cout << "Code" << endl;
    cout << "Run" << endl;
    cout << "Learn" << endl;
'''),
    "علامة الاقتباس والمسار": _prog(r'''    cout << "He said \"Hi\"" << endl;
    cout << "C:\\Users" << endl;
'''),
    "ناتج تعبير حسابي": _prog('''    cout << "Result = " << 12 * 3 + 4 << endl;
'''),
    "ضعف العدد": _prog('''    int n;
    cin >> n;
    cout << n * 2 << endl;
'''),
    "مجموع عددين": _prog('''    int a, b;
    cin >> a >> b;
    cout << a + b << endl;
'''),
    "التحية باسم المستخدم": _prog('''    string name;
    cin >> name;
    cout << "Hello " << name << endl;
''', "#include<string>\n"),
    "تبديل قيمتين": _prog('''    int a, b, temp;
    cin >> a >> b;
    temp = a;
    a = b;
    b = temp;
    cout << a << " " << b << endl;
'''),
}

MORE = [
    {"stage": 7, "lesson": 2, "title": "القسمة العشرية",
     "prompt": "اقرأ عددين صحيحين a ثم b، واطبع ناتج a / b كعدد عشري بمنزلتين بعد الفاصلة بالضبط (مثل 3.50). لن يكون b صفراً.",
     "starter": _prog("    int a, b;\n    // read a and b, then print a / b with 2 digits after the decimal point\n\n",
                      "#include<iomanip>\n"),
     "tests": [{"stdin": "7 2", "expected": "3.50"}, {"stdin": "1 3", "expected": "0.33"},
               {"stdin": "10 4", "expected": "2.50"}, {"stdin": "-9 4", "expected": "-2.25"}],
     "solution": _prog('''    int a, b;
    cin >> a >> b;
    cout << fixed << setprecision(2) << static_cast<double>(a) / b << endl;
''', "#include<iomanip>\n")},
    {"stage": 8, "lesson": 1, "title": "الباقي على 7",
     "prompt": "اقرأ عدداً صحيحاً موجباً n واطبع باقي قسمته على 7 وحده.",
     "starter": _prog("    int n;\n    // read n and print the remainder of n divided by 7\n\n"),
     "tests": [{"stdin": "20", "expected": "6"}, {"stdin": "7", "expected": "0"},
               {"stdin": "100", "expected": "2"}],
     "solution": _prog('''    int n;
    cin >> n;
    cout << n % 7 << endl;
''')},
    {"stage": 8, "lesson": 1, "title": "تحويل الثواني",
     "prompt": "اقرأ عدد ثوانٍ صحيحاً s، واطبع عدد الدقائق الكاملة ثم مسافة ثم الثواني المتبقية. مثال: 125 تعطي 2 5.",
     "starter": _prog("    int s;\n    // read s, print minutes then remaining seconds\n\n"),
     "tests": [{"stdin": "125", "expected": "2 5"}, {"stdin": "3600", "expected": "60 0"},
               {"stdin": "59", "expected": "0 59"}],
     "solution": _prog('''    int s;
    cin >> s;
    cout << s / 60 << " " << s % 60 << endl;
''')},
    {"stage": 9, "lesson": 1, "title": "زوجي أم فردي",
     "prompt": "اقرأ عدداً صحيحاً n، واطبع Even إن كان زوجياً أو Odd إن كان فردياً (وحدها دون أي نص آخر).",
     "starter": _prog("    int n;\n    // read n, print Even or Odd\n\n"),
     "tests": [{"stdin": "4", "expected": "Even"}, {"stdin": "7", "expected": "Odd"},
               {"stdin": "0", "expected": "Even"}, {"stdin": "-3", "expected": "Odd"}],
     "solution": _prog('''    int n;
    cin >> n;
    if (n % 2 == 0)
    {
        cout << "Even" << endl;
    }
    else
    {
        cout << "Odd" << endl;
    }
''')},
    {"stage": 9, "lesson": 2, "title": "تقدير الدرجة",
     "prompt": "اقرأ درجة صحيحة، واطبع حرفاً واحداً فقط: A إن كانت 90 فأكثر، وB إن كانت 80 فأكثر، وC إن كانت 70 فأكثر، وإلا F.",
     "starter": _prog("    int score;\n    // read score and print A, B, C or F\n\n"),
     "tests": [{"stdin": "95", "expected": "A"}, {"stdin": "85", "expected": "B"},
               {"stdin": "70", "expected": "C"}, {"stdin": "50", "expected": "F"},
               {"stdin": "90", "expected": "A"}, {"stdin": "80", "expected": "B"}],
     "solution": _prog('''    int score;
    cin >> score;
    if (score >= 90)
    {
        cout << "A" << endl;
    }
    else if (score >= 80)
    {
        cout << "B" << endl;
    }
    else if (score >= 70)
    {
        cout << "C" << endl;
    }
    else
    {
        cout << "F" << endl;
    }
''')},
    {"stage": 9, "lesson": 3, "title": "العدد الأكبر",
     "prompt": "اقرأ عددين صحيحين واطبع الأكبر منهما وحده. (يمكنك استخدام العامل الشرطي الثلاثي).",
     "starter": _prog("    int a, b;\n    // read a and b, print the larger one\n\n"),
     "tests": [{"stdin": "3 8", "expected": "8"}, {"stdin": "9 2", "expected": "9"},
               {"stdin": "5 5", "expected": "5"}, {"stdin": "-1 -7", "expected": "-1"}],
     "solution": _prog('''    int a, b;
    cin >> a >> b;
    cout << ((a > b) ? a : b) << endl;
''')},
    {"stage": 10, "lesson": 1, "title": "اسم اليوم",
     "prompt": "اقرأ رقم يوم من 1 إلى 7 (1 = Monday ... 7 = Sunday) واطبع اسمه بالإنجليزية بالضبط (Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday). وإن كان الرقم خارج المدى فاطبع Invalid. استخدم switch.",
     "starter": _prog("    int day;\n    // read day and print its name using switch\n\n"),
     "tests": [{"stdin": "1", "expected": "Monday"}, {"stdin": "4", "expected": "Thursday"},
               {"stdin": "7", "expected": "Sunday"}, {"stdin": "9", "expected": "Invalid"},
               {"stdin": "0", "expected": "Invalid"}],
     "solution": _prog('''    int day;
    cin >> day;
    switch (day)
    {
        case 1: cout << "Monday" << endl; break;
        case 2: cout << "Tuesday" << endl; break;
        case 3: cout << "Wednesday" << endl; break;
        case 4: cout << "Thursday" << endl; break;
        case 5: cout << "Friday" << endl; break;
        case 6: cout << "Saturday" << endl; break;
        case 7: cout << "Sunday" << endl; break;
        default: cout << "Invalid" << endl;
    }
''')},
    {"stage": 10, "lesson": 2, "title": "حرف علة أم ساكن",
     "prompt": "اقرأ حرفاً إنجليزياً صغيراً واحداً، واطبع Vowel إن كان من a e i o u وإلا Consonant. استخدم switch بتجميع الحالات.",
     "starter": _prog("    char c;\n    // read c and print Vowel or Consonant\n\n"),
     "tests": [{"stdin": "a", "expected": "Vowel"}, {"stdin": "e", "expected": "Vowel"},
               {"stdin": "u", "expected": "Vowel"}, {"stdin": "b", "expected": "Consonant"},
               {"stdin": "z", "expected": "Consonant"}],
     "solution": _prog('''    char c;
    cin >> c;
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
''')},
    {"stage": 11, "lesson": 1, "title": "عدّ تنازلي",
     "prompt": "اقرأ عدداً صحيحاً n (لا يقل عن 1) واطبع الأعداد من n نزولاً إلى 1 في سطر واحد، يفصل بينها مسافة. مثال: 5 تعطي 5 4 3 2 1.",
     "starter": _prog("    int n;\n    // read n and count down to 1\n\n"),
     "tests": [{"stdin": "5", "expected": "5 4 3 2 1"}, {"stdin": "1", "expected": "1"},
               {"stdin": "3", "expected": "3 2 1"}],
     "solution": _prog('''    int n;
    cin >> n;
    for (int i = n; i >= 1; i--)
    {
        cout << i;
        if (i > 1)
        {
            cout << " ";
        }
    }
    cout << endl;
''')},
    {"stage": 11, "lesson": 2, "title": "مجموع من 1 إلى n",
     "prompt": "اقرأ عدداً صحيحاً n (لا يقل عن 1) واطبع مجموع الأعداد من 1 إلى n وحده.",
     "starter": _prog("    int n;\n    // read n and print 1 + 2 + ... + n\n\n"),
     "tests": [{"stdin": "5", "expected": "15"}, {"stdin": "10", "expected": "55"},
               {"stdin": "1", "expected": "1"}, {"stdin": "100", "expected": "5050"}],
     "solution": _prog('''    int n, sum = 0;
    cin >> n;
    for (int i = 1; i <= n; i++)
    {
        sum += i;
    }
    cout << sum << endl;
''')},
    {"stage": 11, "lesson": 2, "title": "جدول الضرب",
     "prompt": "اقرأ عدداً صحيحاً n، واطبع حاصل ضربه في 1 ثم 2 ثم 3 ثم 4 ثم 5 في سطر واحد يفصل بينها مسافة. مثال: 3 تعطي 3 6 9 12 15.",
     "starter": _prog("    int n;\n    // read n and print n*1 ... n*5 on one line\n\n"),
     "tests": [{"stdin": "3", "expected": "3 6 9 12 15"},
               {"stdin": "7", "expected": "7 14 21 28 35"},
               {"stdin": "0", "expected": "0 0 0 0 0"}],
     "solution": _prog('''    int n;
    cin >> n;
    for (int i = 1; i <= 5; i++)
    {
        cout << n * i;
        if (i < 5)
        {
            cout << " ";
        }
    }
    cout << endl;
''')},
    {"stage": 12, "lesson": 1, "title": "الزيادة البادئة واللاحقة",
     "prompt": "اقرأ عدداً صحيحاً x، ثم اطبع في ثلاثة أسطر: قيمة x++ ثم قيمة x ثم قيمة ++x (كل واحدة في سطر مستقل وبهذا الترتيب).",
     "starter": _prog("    int x;\n    // read x, then print x++, x, ++x on three lines\n\n"),
     "tests": [{"stdin": "5", "expected": "5\n6\n7"}, {"stdin": "0", "expected": "0\n1\n2"},
               {"stdin": "-2", "expected": "-2\n-1\n0"}],
     "solution": _prog('''    int x;
    cin >> x;
    cout << x++ << endl;
    cout << x << endl;
    cout << ++x << endl;
''')},
]
