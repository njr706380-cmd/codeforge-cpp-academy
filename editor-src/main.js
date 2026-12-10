import { EditorView, basicSetup } from "codemirror";
import { EditorState, Compartment } from "@codemirror/state";
import { keymap } from "@codemirror/view";
import { indentWithTab } from "@codemirror/commands";
import { cpp } from "@codemirror/lang-cpp";
import { oneDark } from "@codemirror/theme-one-dark";

function isDark() {
  return document.documentElement.getAttribute("data-theme") !== "light";
}

function create(parent, doc, opts) {
  opts = opts || {};
  var themeConf = new Compartment();

  var layout = EditorView.theme({
    "&": { height: "340px", fontSize: "14px" },
    ".cm-scroller": {
      overflow: "auto",
      fontFamily: "ui-monospace, Menlo, Consolas, monospace"
    }
  });

  var view = new EditorView({
    parent: parent,
    state: EditorState.create({
      doc: doc,
      extensions: [
        basicSetup,
        cpp(),
        layout,
        themeConf.of(isDark() ? oneDark : []),
        keymap.of([
          indentWithTab,
          { key: "Mod-Enter", run: function () { if (opts.onRun) opts.onRun(); return true; } }
        ]),
        EditorView.updateListener.of(function (u) {
          if (u.docChanged && opts.onChange) opts.onChange();
        })
      ]
    })
  });

  new MutationObserver(function () {
    view.dispatch({ effects: themeConf.reconfigure(isDark() ? oneDark : []) });
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  return {
    getValue: function () { return view.state.doc.toString(); },
    setValue: function (s) {
      view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: s } });
    },
    focus: function () { view.focus(); }
  };
}

window.CFEditor = { create: create };
