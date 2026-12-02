/* MGU22 application UI primitives.
 * These are project-side interaction helpers, not extracted BMW runtime code.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.MGU22UI = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  function escapeHTML(value) {
    return String(value == null ? "" : value).replace(/[&<>"']/g, function (char) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char];
    });
  }

  function renderListRow(model) {
    const item = model || {};
    const classes = ["item"];
    if (item.selected) classes.push("selected");
    if (item.disabled) classes.push("disabled");
    const disabled = Boolean(item.disabled);
    return '<div class="' + classes.join(" ") + '" role="option" aria-selected="' +
      String(Boolean(item.selected)) + '" aria-disabled="' + String(disabled) +
      '" tabindex="' + (disabled ? "-1" : "0") + '">' +
      '<div class="glyph" aria-hidden="true">' + escapeHTML(item.icon || "") + "</div>" +
      '<div class="itemcopy"><strong>' + escapeHTML(item.title || "") + "</strong>" +
      (item.subtitle ? "<small>" + escapeHTML(item.subtitle) + "</small>" : "") + "</div>" +
      (item.value ? '<div class="value">' + escapeHTML(item.value) + "</div>" : "") +
      '<div class="chevron" aria-hidden="true">›</div></div>';
  }

  function renderDetailRow(label, value) {
    return '<div class="detail-row"><label>' + escapeHTML(label) +
      '</label><output>' + escapeHTML(value) + "</output></div>";
  }

  function formatSigned(value) {
    const number = Number(value);
    return number > 0 ? "+" + number : String(number).replace("-", "−");
  }

  function setSelected(container, item) {
    const items = Array.from(container.querySelectorAll(".item"));
    items.forEach(function (row) {
      const selected = row === item;
      row.classList.toggle("selected", selected);
      row.setAttribute("aria-selected", String(selected));
      row.tabIndex = selected ? 0 : -1;
    });
    if (item && typeof item.focus === "function") item.focus();
  }

  function mountNavigation(root) {
    if (!root) return;
    const buttons = Array.from(root.querySelectorAll("[data-screen]"));
    const screens = Array.from(root.querySelectorAll(".screen"));
    function activate(button) {
      const target = button.getAttribute("data-screen");
      buttons.forEach(function (candidate) {
        const active = candidate === button;
        candidate.classList.toggle("active", active);
        candidate.setAttribute("aria-selected", String(active));
        candidate.tabIndex = active ? 0 : -1;
      });
      screens.forEach(function (screen) {
        const active = screen.id === "screen-" + target;
        screen.classList.toggle("active", active);
        screen.hidden = !active;
      });
    }
    buttons.forEach(function (button, index) {
      button.setAttribute("role", "tab");
      button.tabIndex = button.classList.contains("active") ? 0 : -1;
      button.addEventListener("click", function () { activate(button); });
      button.addEventListener("keydown", function (event) {
        let next = index;
        if (event.key === "ArrowRight") next = (index + 1) % buttons.length;
        else if (event.key === "ArrowLeft") next = (index - 1 + buttons.length) % buttons.length;
        else if (event.key === "Home") next = 0;
        else if (event.key === "End") next = buttons.length - 1;
        else return;
        event.preventDefault();
        activate(buttons[next]);
        buttons[next].focus();
      });
    });
    const nav = buttons[0] && buttons[0].parentElement;
    if (nav) nav.setAttribute("role", "tablist");
    screens.forEach(function (screen) {
      screen.setAttribute("role", "tabpanel");
      screen.hidden = !screen.classList.contains("active");
    });
  }

  function mountSelectableLists(root) {
    if (!root) return;
    root.querySelectorAll(".rows").forEach(function (container) {
      const items = Array.from(container.querySelectorAll(".item"));
      if (!items.length) return;
      container.setAttribute("role", "listbox");
      items.forEach(function (item) {
        const selected = item.classList.contains("selected");
        item.setAttribute("role", "option");
        item.setAttribute("aria-selected", String(selected));
        item.setAttribute("aria-disabled", String(item.classList.contains("disabled")));
        item.tabIndex = selected ? 0 : -1;
        item.addEventListener("click", function () {
          if (!item.classList.contains("disabled")) setSelected(container, item);
        });
        item.addEventListener("keydown", function (event) {
          const enabled = items.filter(function (candidate) {
            return !candidate.classList.contains("disabled") && !candidate.hidden;
          });
          const current = enabled.indexOf(item);
          if (current < 0) return;
          let next = current;
          if (event.key === "ArrowDown") next = Math.min(current + 1, enabled.length - 1);
          else if (event.key === "ArrowUp") next = Math.max(current - 1, 0);
          else if (event.key === "Home") next = 0;
          else if (event.key === "End") next = enabled.length - 1;
          else if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            setSelected(container, item);
            return;
          } else return;
          event.preventDefault();
          setSelected(container, enabled[next]);
        });
      });
    });
  }

  function mountRangeOutputs(root) {
    if (!root) return;
    root.querySelectorAll('input[type="range"]').forEach(function (input) {
      const output = input.parentElement.querySelector("output") ||
        (input.closest(".control") && input.closest(".control").querySelector("output"));
      if (!output) return;
      const update = function () {
        const value = input.value;
        output.textContent = input.closest(".band") ? formatSigned(value) :
          (input.id === "eff-slider" ? value + " / " + input.max : value);
        input.setAttribute("aria-valuetext", output.textContent);
      };
      input.addEventListener("input", update);
      update();
    });
  }

  function mountSearchFilter(root) {
    if (!root) return;
    const input = root.querySelector(".search");
    const container = root.querySelector("#function-list");
    if (!input || !container) return;
    input.addEventListener("input", function () {
      const query = input.value.trim().toLocaleLowerCase();
      container.querySelectorAll(".item").forEach(function (row) {
        row.hidden = !row.textContent.toLocaleLowerCase().includes(query);
      });
    });
  }

  function mount(root) {
    mountNavigation(root);
    mountSelectableLists(root);
    mountRangeOutputs(root);
    mountSearchFilter(root);
  }

  return {
    escapeHTML: escapeHTML,
    renderListRow: renderListRow,
    renderDetailRow: renderDetailRow,
    formatSigned: formatSigned,
    mountNavigation: mountNavigation,
    mountSelectableLists: mountSelectableLists,
    mountRangeOutputs: mountRangeOutputs,
    mountSearchFilter: mountSearchFilter,
    mount: mount
  };
});
