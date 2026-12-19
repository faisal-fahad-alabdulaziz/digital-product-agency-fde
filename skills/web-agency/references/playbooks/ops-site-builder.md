# From root cause to an operations website (and where to build it)

The core purpose of this plugin: after the real cause of an operations problem is found, design the website or web tool that removes that cause, choose where to build and host it, and teach the user how to build, run and maintain it. Be completely frank throughout.

## 1. Start from the cause, not the symptom
- State the confirmed (or best-supported) root cause and what the tool must change: remove a manual step, enforce a rule at the point of work, make a hidden number visible, catch an error before it happens, or hand work over cleanly.
- If the cause is a process or ownership issue that a tool would only hide, say so plainly and recommend the process fix first. A tool is not always the answer.
- Define success with the same calculator KPI used in the diagnosis, plus a guardrail.

## 1b. Check for an existing tool first
If the user or company already has a tool that does most of this, extending it (`site-improve`) usually beats a second tool that must be maintained and distributed separately. Say so.

## 2. Decide what kind of solution it needs (ask these, in order)
| Question | If yes → |
|---|---|
| Does one person use it on one device, with files in and files/prints out? | **Standalone HTML** (single file) is enough |
| Do several people need to see **the same data** (shared list, shared status, history)? | needs a **shared data store** → not plain HTML alone |
| Does it need logins, roles (supervisor vs TL), or an audit trail of who changed what? | needs **authentication + a backend** |
| Does it handle personal data (names, IDs, attendance, pay) or company-confidential data? | must stay inside **company-approved systems** (for example the company's Microsoft 365 / SharePoint) unless IT approves otherwise |
| Must it pull data automatically from WMS/ERP or send alerts/emails? | needs **integration/automation** (APIs, Power Automate, Apps Script, n8n) and usually IT approval |
| Must it work offline on the floor or on handheld devices? | **offline-capable web app** (local storage + sync) or keep it a single file |

Say clearly which row decided the answer.

## 3. The options (from simplest to most capable)
Check current pricing, free-tier limits and terms on the official page for the **recommended option and the fallback** at the time of advice, write the check date, and mark the other tiers "not verified". Never quote limits from memory.

| Tier | Options (official sites) | Good for | Limits to say out loud |
|---|---|---|---|
| **A. Standalone HTML (free, no hosting)** | one `.html` file opened in the browser; shared by email, WhatsApp, a shared drive, or SharePoint/OneDrive | calculators, report builders, printable sheets, upload-a-file-get-a-result tools (like Mueen-style tools) | no shared data between users; each person's browser storage is separate and can be cleared; no logins; versions spread as copies (fix: one master copy in a company location with a visible version number). Reading `.xlsx` needs an embedded parsing library (check its licence and size) or a CSV export. Distributing the file through SharePoint/OneDrive is still Tier A |
| **B. Free static hosting (link instead of file)** | GitHub Pages (pages.github.com), Cloudflare Pages (pages.cloudflare.com), Netlify (netlify.com) | the same tools as A but one up-to-date link for everyone | still no shared data or logins by itself; public by default, so never put company or personal data in it; check company policy before hosting work tools outside |
| **C. Inside the company's Microsoft 365 (usually no extra cost if licensed)** | SharePoint lists / Microsoft Lists, Excel Online + Office Scripts, Power Automate, Power Apps (depends on licence), Forms | shared trackers, handovers, approvals, alerts, data that must stay in the company tenant | needs the right licences and sometimes IT approval; Power Apps premium connectors may cost extra; verify with IT |
| **D. Google Workspace route** | Google Sheets + Apps Script (developers.google.com/apps-script), AppSheet (appsheet.com) | small shared tools, forms, simple apps on a sheet | quotas and execution limits; data lives in Google; company policy may forbid it |
| **E. Low-code app builders (free tier → paid)** | Glide (glideapps.com), AppSheet, Retool (retool.com) | quick multi-user apps with roles on top of a sheet or database | per-user pricing grows with the team; lock-in; export limits |
| **F. Backend-as-a-service + hosted front end (free tier → paid)** | Supabase (supabase.com), Firebase (firebase.google.com), with Vercel (vercel.com), Netlify or Cloudflare Pages | real multi-user web apps: shared data, logins, roles, history, multiple branches | needs development skill and maintenance; free tiers can pause, cap or change; data location and backups must be planned; only the public client key may be in the front end and only with access rules (row-level security) switched on; secret/service keys stay server-side, never in the page |
| **G. Company/self-hosted or n8n-style automation** | company servers, n8n (n8n.io), internal IT platforms | integrations with WMS/ERP, scheduled jobs, alerts | needs IT ownership, security review, monitoring |

## 4. Recommend one, with a fallback, and be frank
A narrow "where should I build it" question gets a short answer: recommendation, fallback, why, cost check, frank limits, first steps. The full report format is for full engagements.
If the request is "build it" but its constraints cannot all be met (for example a single HTML file that must hold one live shared list), do not build: explain the conflict and ask which constraint to relax, with the options.

- Pick the **simplest tier that removes the cause** and meets the data and access needs. Give one recommendation and one fallback, and say why the others lose.
- Always state: monthly cost drivers (verified or "not verified"), who maintains it, what happens when that person leaves, where the data lives, how to back it up, how to export and leave (lock-in), and what IT/company approval is needed.
- Be direct about weak ideas: "this won't solve the cause", "plain HTML cannot share data between branches", "free hosting is public, do not put attendance data there", "this needs IT", "this is more maintenance than the problem is worth". No flattery, no false comfort.
- Never put personal or confidential operations data on public hosting or a free external service without the company's approval.

## 5. Teach the build (learning mode)
When the user wants to build it themselves or learn:
1. Explain the plan in plain words: screens, data, rules, who does what.
2. Give the build in small steps, each with: what we do, why, where to click or what to write (from verified official docs), and how to check it worked.
3. Keep rules and thresholds in an editable config, not hard-coded, so the user can change them later (everything is changeable).
4. Reuse the calculator logic and the synthetic test file: the tool must reproduce the calculator's numbers before it is used for real.
5. Finish with an operations manual: how to use it, update it, back it up, roll back, and who owns it.

## 6. Then build through this plugin
- Plan: `site-build-new` (new) or `site-improve` (existing tool), using `ops/templates/tool-spec.md` and `templates/platform-comparison.md`.
- Build: `site-implement`, only with explicit scope.
- Publish (when the user asks for a link): follow `playbooks/publish-website.md` (secrets scan, GitHub, Vercel or Cloudflare Pages, live verification, hand-over). Connecting to live company systems still needs separate approval.
- Pilot: 3–7 days in shadow mode, measured with the same calculator KPI, then scale / adjust / stop.
- After: standardise, automate step by step, control and keep improving with `playbooks/sustain-and-evolve.md`; keep the whole path in `templates/solution-roadmap.md`.
