(function () {
  "use strict";
  var root = document.querySelector(".pg");
  if (!root) return;

  var samples = [];
  try { samples = JSON.parse(document.getElementById("samples-data").textContent); } catch (e) {}

  var csrf = root.getAttribute("data-csrf");
  var draftKey = root.getAttribute("data-draft-key");
  var host = document.getElementById("editor");
  var fallback = document.getElementById("fallback");
  var out = document.getElementById("output");
  var statusEl = document.getElementById("status");
  var runBtn = document.getElementById("run-btn");
  var resetBtn = document.getElementById("reset-btn");
  var clearBtn = document.getElementById("clear-btn");
  var select = document.getElementById("sample-select");

  var ed = null, saveTimer = null, loadedCode = null;

  function getCode() { return ed ? ed.getValue() : fallback.value; }
  function setCode(s) { if (ed) { ed.setValue(s); } else { fallback.value = s; } }
  function saveDraft() { try { localStorage.setItem(draftKey, getCode()); } catch (e) {} }
  function onChange() { clearTimeout(saveTimer); saveTimer = setTimeout(saveDraft, 500); }

  function show(text, cls) {
    out.textContent = text;
    out.className = "code" + (cls ? " " + cls : "");
  }
  function setStatus(text, cls) {
    statusEl.textContent = text || "";
    statusEl.className = cls || "muted";
  }

  function findSample(id) {
    for (var i = 0; i < samples.length; i++) { if (samples[i].id === id) return samples[i]; }
    return null;
  }

  function isModified() {
    var cur = getCode();
    return cur.trim() !== "" && cur !== loadedCode;
  }

  function loadCode(code) {
    setCode(code);
    loadedCode = code;
    saveDraft();
    show("اضغط «تشغيل» لرؤية الناتج هنا.", "");
    setStatus("", "");
  }

  // ---- initial content ----
  var saved = null;
  try { saved = localStorage.getItem(draftKey); } catch (e) {}
  var initial;
  if (saved !== null) {
    initial = saved;
  } else {
    initial = samples.length ? samples[0].code : "";
    loadedCode = initial;
    if (samples.length) select.value = samples[0].id;
  }

  if (window.CFEditor) {
    try {
      ed = window.CFEditor.create(host, initial, { onChange: onChange, onRun: run });
    } catch (e) { ed = null; }
  }
  if (!ed) {
    host.hidden = true;
    fallback.hidden = false;
    fallback.value = initial;
    fallback.addEventListener("input", onChange);
    fallback.addEventListener("keydown", function (ev) {
      if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") { ev.preventDefault(); run(); }
    });
  }

  // ---- toolbar ----
  select.addEventListener("change", function () {
    var s = findSample(select.value);
    if (!s) return;
    if (isModified() && !window.confirm("سيُستبدل الكود الحالي بالمثال المختار. متابعة؟")) {
      select.value = "";
      return;
    }
    loadCode(s.code);
  });

  resetBtn.addEventListener("click", function () {
    var base = loadedCode !== null ? loadedCode : (samples.length ? samples[0].code : "");
    if (isModified() && !window.confirm("سيُرجَع الكود إلى آخر مثال حمّلته. متابعة؟")) return;
    loadCode(base);
  });

  clearBtn.addEventListener("click", function () {
    if (getCode().trim() !== "" && !window.confirm("هل تريد مسح الكود كاملاً؟")) return;
    setCode("");
    saveDraft();
    show("اضغط «تشغيل» لرؤية الناتج هنا.", "");
    setStatus("", "");
  });

  runBtn.addEventListener("click", run);

  // ---- run ----
  function render(d) {
    d = d || {};
    switch (d.status) {
      case "success":
        setStatus("نجح التنفيذ", "status-ok");
        show(d.stdout ? d.stdout : "(لا يوجد ناتج)", "");
        break;
      case "compile_error":
        setStatus("خطأ في الترجمة", "status-err");
        show(d.compile_output || "", "err");
        break;
      case "runtime_error":
        setStatus("خطأ أثناء التشغيل", "status-err");
        show((d.stdout || "") + (d.message ? "\n[" + d.message + "]" : "") + (d.stderr ? "\n--- stderr ---\n" + d.stderr : ""), "err");
        break;
      case "timeout":
        setStatus("تجاوز الوقت المسموح", "status-err");
        show(d.message || "تجاوز البرنامج الوقت المسموح.", "err");
        break;
      case "disabled":
        setStatus("التشغيل معطّل", "status-warn");
        show(d.message || "", "");
        break;
      default:
        setStatus("تعذّر التنفيذ", "status-err");
        show(d.message || "حدث خطأ غير متوقع.", "err");
    }
  }

  function run() {
    if (runBtn.disabled) return;
    runBtn.disabled = true;
    setStatus("جارٍ الإرسال…", "muted");
    fetch("/api/run", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
      body: JSON.stringify({ code: getCode(), stdin: (document.getElementById("stdin") || {}).value || "" })
    }).then(function (r) {
      return r.json().then(function (d) { return d; }, function () {
        return { status: "error", message: "ردّ غير متوقع من الخادم (قد تكون الجلسة انتهت)." };
      });
    }).then(render).catch(function () {
      render({ status: "error", message: "تعذّر الاتصال بالخادم." });
    }).then(function () { runBtn.disabled = false; });
  }
})();
