
document.addEventListener("DOMContentLoaded", function() {
    if(!document.getElementById("code-editor")) return;
    var editor = CodeMirror.fromTextArea(document.getElementById("code-editor"), {
        lineNumbers: true, mode: "text/x-c++src", theme: "dracula", indentUnit: 4, matchBrackets: true
    });
    editor.setValue('#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello, CodeForge!" << endl;\n    return 0;\n}');
    
    document.getElementById("run-btn").onclick = function() {
        const out = document.getElementById("output-console");
        out.textContent = "⏳ جاري التشغيل...";
        fetch('/api/run_code', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({code: editor.getValue()})
        }).then(r => r.json()).then(data => {
            out.textContent = data.output || "لا يوجد ناتج.";
            out.style.color = data.status === 'success' ? '#00f3ff' : '#fca5a5';
        }).catch(() => { out.textContent = "خطأ في الاتصال بالسيرفر."; });
    };
    document.getElementById("clear-btn").onclick = function() {
        editor.setValue("");
        document.getElementById("output-console").textContent = "جاهز للتشغيل...";
    };
});
