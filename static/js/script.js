(() => {
  const editor = document.getElementById("code-editor");
  const picker = document.getElementById("example-picker");
  const gutter = document.getElementById("line-gutter");
  const lineCount = document.getElementById("line-count");
  const clearButton = document.getElementById("clear-editor");

  if (editor) {
    const examples = {
      basic: "int count = 42;\nfloat temperature = 23.5;",
      multiple: "int apples = 12;\nint oranges = 8;\nfloat total = 20.0;",
      strings: "char grade = 'A';\nint score = 95;\nchar initial = 'K';",
      invalid: "int quantity = 10\nfloat price = 4.5;"
    };

    const syncEditor = () => {
      const lines = editor.value.split("\n").length;
      gutter.textContent = Array.from({length: lines}, (_, i) => i + 1).join("\n");
      lineCount.textContent = lines + (lines === 1 ? " line" : " lines");
    };

    editor.addEventListener("input", syncEditor);
    editor.addEventListener("scroll", () => { gutter.scrollTop = editor.scrollTop; });
    editor.addEventListener("keydown", event => {
      if (event.key === "Tab") {
        event.preventDefault();
        const start = editor.selectionStart;
        const end = editor.selectionEnd;
        editor.setRangeText("    ", start, end, "end");
        syncEditor();
      }
    });

    picker?.addEventListener("change", () => {
      if (examples[picker.value]) {
        editor.value = examples[picker.value];
        syncEditor();
        editor.focus();
      }
    });

    clearButton?.addEventListener("click", () => {
      editor.value = "";
      if (picker) picker.value = "";
      syncEditor();
      editor.focus();
    });

    syncEditor();
  }

  const tabs = document.querySelectorAll(".output-tab");
  const panes = document.querySelectorAll(".tab-pane");
  tabs.forEach(tab => {
    tab.addEventListener("click", () => {
      tabs.forEach(item => {
        const active = item === tab;
        item.classList.toggle("active", active);
        item.setAttribute("aria-selected", active ? "true" : "false");
      });
      panes.forEach(pane => pane.classList.toggle("active", pane.dataset.pane === tab.dataset.tab));
    });
  });
})();
