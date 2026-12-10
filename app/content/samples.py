"""Ready-made example programs for the playground (university style)."""

SAMPLES = [
    {
        "id": "hello",
        "title": "Hello, World!",
        "code": '''#include<iostream>
using namespace std;
int main()
{
    cout << "Hello, World!" << endl;
    return 0;
}
''',
    },
    {
        "id": "two-lines",
        "title": "طباعة عدة أسطر",
        "code": '''#include<iostream>
using namespace std;
int main()
{
    cout << "I am learning C++" << endl;
    cout << "Welcome to CODEFORGE" << endl;
    return 0;
}
''',
    },
    {
        "id": "arithmetic",
        "title": "العمليات الحسابية",
        "code": '''#include<iostream>
using namespace std;
int main()
{
    int a = 12;
    int b = 5;
    cout << "a + b = " << a + b << endl;
    cout << "a - b = " << a - b << endl;
    cout << "a * b = " << a * b << endl;
    cout << "a / b = " << a / b << endl;
    cout << "a % b = " << a % b << endl;
    return 0;
}
''',
    },
    {
        "id": "input-sum",
        "title": "قراءة عددين وجمعهما (cin)",
        "code": '''#include<iostream>
using namespace std;
int main()
{
    int a, b;
    cout << "Enter two numbers: ";
    cin >> a >> b;
    cout << "Sum = " << a + b << endl;
    return 0;
}
''',
    },
    {
        "id": "condition",
        "title": "الشرط if / else",
        "code": '''#include<iostream>
using namespace std;
int main()
{
    int age = 20;
    if (age >= 18)
    {
        cout << "Adult" << endl;
    }
    else
    {
        cout << "Minor" << endl;
    }
    return 0;
}
''',
    },
    {
        "id": "loop",
        "title": "حلقة for: مجموع 1 إلى 5",
        "code": '''#include<iostream>
using namespace std;
int main()
{
    int sum = 0;
    for (int i = 1; i <= 5; i++)
    {
        sum += i;
    }
    cout << "Sum = " << sum << endl;
    return 0;
}
''',
    },
    {
        "id": "function",
        "title": "دالة بسيطة",
        "code": '''#include<iostream>
using namespace std;
int add(int x, int y)
{
    return x + y;
}
int main()
{
    cout << add(3, 4) << endl;
    return 0;
}
''',
    },
    {
        "id": "error",
        "title": "مثال على خطأ ترجمة (فاصلة منقوطة ناقصة)",
        "expect_error": True,
        "code": '''#include<iostream>
using namespace std;
int main()
{
    cout << "Missing semicolon" << endl
    return 0;
}
''',
    },
]
