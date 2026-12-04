/* MGU22 HMI application-shell adapter.
 * This is a project-side input/lifecycle boundary informed by the IDEmuEx MGU22
 * environment model. It is not BMW runtime code and does not issue vehicle commands.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.MGU22HMI = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const FOCUSABLE = [
    "button:not(:disabled)",
    "a[href]",
    "input:not(:disabled)",
    "select:not(:disabled)",
    "textarea:not(:disabled)",
    '[tabindex]:not([tabindex="-1"])'
  ].join(",");

  function create(root, options) {
    if (!root || !root.querySelectorAll) throw new TypeError("MGU22HMI requires an application root");
    const config = options || {};
    const navSelector = config.navSelector || "[data-screen]";
    const screens = Array.from(root.querySelectorAll(".screen"));
    const nav = Array.from(root.querySelectorAll(navSelector));
    let active = true;
    let focusedIndex = -1;
    let disposed = false;

    function currentScreen() {
      return screens.find(function (screen) { return screen.classList.contains("active"); }) || screens[0] || root;
    }

    function focusables() {
      const screen = currentScreen();
      const candidates = [];
      nav.forEach(function (node) { if (!node.disabled && node.getAttribute("aria-hidden") !== "true") candidates.push(node); });
      Array.from(screen.querySelectorAll(FOCUSABLE)).forEach(function (node) {
        if (!node.closest(".screen") || node.closest(".screen") === screen) candidates.push(node);
      });
      return candidates.filter(function (node, index) {
        return candidates.indexOf(node) === index && !node.hidden && node.getAttribute("aria-hidden") !== "true" &&
          !node.closest("[hidden]") && !node.closest(".disabled") && !node.closest('[aria-disabled="true"]');
      });
    }

    function publish(type, detail) {
      root.dispatchEvent(new CustomEvent("mgu22:hmi-state", {
        bubbles: true,
        detail: Object.assign({ type: type, active: active, screen: currentScreen().id || null }, detail || {})
      }));
    }

    function focusAt(index) {
      const items = focusables();
      if (!items.length) { focusedIndex = -1; return false; }
      focusedIndex = (index % items.length + items.length) % items.length;
      items[focusedIndex].focus();
      publish("focus", { index: focusedIndex, count: items.length });
      return true;
    }

    function activateScreen(name) {
      const button = nav.find(function (item) { return item.getAttribute("data-screen") === name; });
      if (!button || button.disabled) return false;
      button.click();
      focusedIndex = -1;
      publish("navigate", { target: name });
      return true;
    }

    function input(message) {
      if (disposed || !active || !message || typeof message.type !== "string") return false;
      const type = message.type;
      if (type === "rotary") {
        const delta = Number(message.delta);
        if (!Number.isFinite(delta) || delta === 0) return false;
        const items = focusables();
        const current = items.indexOf(root.ownerDocument.activeElement);
        return focusAt((current < 0 ? 0 : current) + (delta > 0 ? 1 : -1) * Math.max(1, Math.abs(Math.trunc(delta))));
      }
      if (type === "select") {
        const target = root.ownerDocument.activeElement;
        if (!target || !root.contains(target) || target.disabled) return false;
        target.click();
        publish("select");
        return true;
      }
      if (type === "touch") {
        const target = message.target;
        if (typeof target !== "string" || !target.trim()) return false;
        const node = root.querySelector(target);
        if (!node || node.disabled || node.closest("[hidden]") || node.getAttribute("aria-disabled") === "true") return false;
        node.focus();
        node.click();
        publish("touch", { target: target });
        return true;
      }
      if (type === "back" || type === "home") {
        const first = nav[0];
        if (!first) return false;
        const current = currentScreen();
        if (type === "home" || current !== screens[0]) {
          first.click();
          focusedIndex = -1;
          publish(type, { target: first.getAttribute("data-screen") });
          return true;
        }
        publish("back-boundary");
        return false;
      }
      return false;
    }

    function onVisibility() {
      active = !root.ownerDocument.hidden;
      publish(active ? "foreground" : "background");
    }

    root.ownerDocument.addEventListener("visibilitychange", onVisibility);
    publish("created", { screenCount: screens.length, inputModes: ["touch", "rotary", "select", "back", "home"] });

    return Object.freeze({
      input: input,
      getState: function () {
        return Object.freeze({ active: active, screen: currentScreen().id || null, focusedIndex: focusedIndex, disposed: disposed });
      },
      dispose: function () {
        if (disposed) return;
        disposed = true;
        root.ownerDocument.removeEventListener("visibilitychange", onVisibility);
        publish("disposed");
      }
    });
  }

  return Object.freeze({ create: create });
});
