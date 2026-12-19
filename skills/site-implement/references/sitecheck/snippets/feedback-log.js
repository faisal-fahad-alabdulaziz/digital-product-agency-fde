/* Error log + user feedback for single-file tools (no server needed).
   Captures uncaught errors locally, lets the user add a note, and export both as a file to send to the owner.
   Nothing is sent anywhere automatically. Do not log personal data. */
const LOG_KEY = "app_error_log";
const MAX_ENTRIES = 200;

function logEntry(type, message, extra) {
  let log = [];
  try { log = JSON.parse(localStorage.getItem(LOG_KEY) || "[]"); } catch (e) {}
  log.push({ at: new Date().toISOString(), type, message: String(message).slice(0, 500),
             version: (typeof APP !== "undefined" ? APP.version : "?"), extra: extra || null });
  try { localStorage.setItem(LOG_KEY, JSON.stringify(log.slice(-MAX_ENTRIES))); } catch (e) {}
}

window.addEventListener("error", e => logEntry("error", e.message, { line: e.lineno, col: e.colno }));
window.addEventListener("unhandledrejection", e => logEntry("promise", e.reason && e.reason.message || e.reason));

function addFeedback(text) { if (text && text.trim()) logEntry("feedback", text.trim()); }

function exportLog() {
  let log = "[]";
  try { log = localStorage.getItem(LOG_KEY) || "[]"; } catch (e) {}
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([log], { type: "application/json" }));
  a.download = `error-and-feedback-log-${new Date().toISOString().slice(0, 10)}.json`;
  a.click(); URL.revokeObjectURL(a.href);
}
