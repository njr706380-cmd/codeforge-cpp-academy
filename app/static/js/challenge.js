(function () {
  "use strict";
  var root = document.querySelector(".pg");
  if (!root) return;

  var csrf = root.getAttribute("data-csrf");
  var draftKey = root.getAttribute("data-draft-key");
  var submitUrl = root.getAttribute("data-submit-url");
  var starter = "";
  try { starter = JSON.parse(document.getElementById("starter-data").textContent); } catch (e) {}

  var host = document.getElementById("editor");
  var fallback = document.getElementById("fallback");
  var out = document.getElementById("output");
  var resultEl = document.getElementById("result");
  var statusEl = document.getElementById("status");
  var tryBtn = document.getElementById("try-btn");
  var submitBtn = document.getElementById("submit-btn");
  var resetBtn = document.getElementById("reset-btn");
  var ed = null, timer = null;

  function getCode() { return ed ? ed.getValue() : fallback.value; }
  function setCode(s) { if (ed) { ed.setValue(s); } else { fallback.value = s; } }
  function save() { try { localStorage.setItem(draftKey, getCode()); } catch (e) {} }
  function onChange() { clearTimeout(timer); timer = setTimeout(save, 500); }
  function show(el, text, cls) { el.textContent = text; el.className = "code" + (cls ? " " + cls : ""); }

  var saved = null;
  try { saved = localStorage.getItem(draftKey); } catch (e) {}
  var initial = saved !== null ? saved : starter;

  if (window.CFEditor) {
    try { ed = window.CFEditor.create(host, initial, { onChange: onChange, onRun: tryIt }); } catch (e) { ed = null; }
  }
  if (!ed) {
    host.hidden = true;
    fallback.hidden = false;
    fallback.value = initial;
    fallback.addEventListener("input", onChange);
  }

  function post(url, payload, cb) {
    fetch(url, {
      method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRF-Token": csrf },
      body: JSON.stringify(payload)
    }).then(function (r) {
      return r.json().then(function (d) { return d; }, function () {
        return { status: "error", message: "ردّ غير متوقع من الخادم (قد تكون الجلسة انتهت)." };
      });
    }).then(cb).catch(function () {
      cb({ status: "error", message: "تعذّر الاتصال بالخادم." });
    });
  }

  function tryIt() {
    if (tryBtn.disabled) return;
    tryBtn.disabled = true;
    statusEl.textContent = "جارٍ التشغيل…";
    post("/api/run", { code: getCode(), stdin: document.getElementById("stdin").value || "" }, function (d) {
      if (d.status === "success") { statusEl.textContent = "نجح التنفيذ"; show(out, d.stdout || "(لا يوجد ناتج)", ""); }
      else if (d.status === "compile_error") { statusEl.textContent = "خطأ في الترجمة"; show(out, d.compile_output || "", "err"); }
      else if (d.status === "runtime_error") {
        statusEl.textContent = "خطأ أثناء التشغيل";
        show(out, (d.stdout || "") + (d.message ? "\n[" + d.message + "]" : ""), "err");
      } else { statusEl.textContent = "تعذّر التنفيذ"; show(out, d.message || "حدث خطأ غير متوقع.", "err"); }
      tryBtn.disabled = false;
    });
  }

  function submitIt() {
    if (submitBtn.disabled) return;
    submitBtn.disabled = true;
    show(resultEl, "جارٍ التقييم…", "");
    post(submitUrl, { code: getCode() }, function (d) {
      if (d.results === undefined) {
        show(resultEl, d.message || "تعذّر التقييم.", "err");
      } else {
        var lines = [];
        d.results.forEach(function (r) {
          lines.push((r.ok ? "✓" : "✗") + " اختبار " + r.n + (r.ok ? ": ناجح" : ": فشل"));
          if (!r.ok) {
            if (r.detail) lines.push(r.detail);
            if (r.expected !== undefined) {
              lines.push("المتوقع:\n" + r.expected);
              lines.push("ناتجك:\n" + r.actual);
            }
          }
        });
        lines.push(d.passed ? "\nأحسنت! اجتزت التحدي 🎉" : "\nلم يجتز الحل بعد. عدّل الكود وأعد المحاولة.");
        (d.achievements || []).forEach(function (t) { lines.push("🏆 إنجاز جديد: " + t); });
        show(resultEl, lines.join("\n"), d.passed ? "out" : "err");
      }
      submitBtn.disabled = false;
    });
  }

  tryBtn.addEventListener("click", tryIt);
  submitBtn.addEventListener("click", submitIt);
  resetBtn.addEventListener("click", function () {
    if (window.confirm("سيُستبدل كودك الحالي بالكود الأولي. متابعة؟")) { setCode(starter); save(); }
  });
})();
