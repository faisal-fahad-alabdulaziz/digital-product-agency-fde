/* Release kit for single-file tools. Paste inside <script>, adapt names, keep it small.
   1) Visible version   2) Version + rules version in every export   3) Backup / restore of saved data
   Everything here is optional and editable. */
const APP = { name: "My Tool", version: "1.0.0", rulesVersion: "1.0" };   // bump on every release (see CHANGELOG)

function showVersion(el) {                       // el: a small footer element
  el.textContent = `${APP.name} v${APP.version} · rules v${APP.rulesVersion}`;
}

function stampExport(rows) {                     // add provenance to every exported table (array of arrays)
  return [[`${APP.name} v${APP.version}`, `rules v${APP.rulesVersion}`, new Date().toISOString()], ...rows];
}

function safeLoad(key, fallback) {               // localStorage can be blocked or cleared: never crash
  try { const v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; } catch (e) { return fallback; }
}
function safeSave(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); return true; }
  catch (e) { alertBox("Could not save in this browser. Use Backup to keep a copy. / تعذّر الحفظ في المتصفح، خذ نسخة احتياطية."); return false; }
}

function backup(keys) {                          // download all saved data as one JSON file
  const data = { app: APP, savedAt: new Date().toISOString(), data: {} };
  keys.forEach(k => data.data[k] = safeLoad(k, null));
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
  a.download = `${APP.name.replace(/\s+/g, "-")}-backup-${new Date().toISOString().slice(0, 10)}.json`;
  a.click(); URL.revokeObjectURL(a.href);
}

function restore(file, onDone) {                 // restore from a backup file chosen by the user
  const r = new FileReader();
  r.onload = () => {
    try {
      const b = JSON.parse(r.result);
      if (!b || !b.data) throw new Error("not a backup file");
      Object.entries(b.data).forEach(([k, v]) => safeSave(k, v));
      onDone && onDone(null, b);
    } catch (e) { onDone && onDone(e); }
  };
  r.readAsText(file);
}

function alertBox(msg) {                         // on-page message instead of alert()
  let el = document.getElementById("app-message");
  if (!el) { el = document.createElement("div"); el.id = "app-message"; el.setAttribute("role", "status");
    el.style.cssText = "position:fixed;bottom:12px;inset-inline:12px;padding:10px;border-radius:8px;background:#222;color:#fff;z-index:9999";
    document.body.appendChild(el); }
  el.textContent = msg; clearTimeout(el._t); el._t = setTimeout(() => el.remove(), 6000);
}
