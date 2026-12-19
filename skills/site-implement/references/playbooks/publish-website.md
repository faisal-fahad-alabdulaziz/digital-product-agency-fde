# Publish a website: build → GitHub → Vercel (or Cloudflare Pages) → verify → hand over

Use when the user asks to publish, deploy, put online, or "give me a link" for a website or web tool ("انشر الموقع", "ارفعه على Vercel", "أبي رابط"). The user's explicit request to publish is the approval for that publish; still confirm the target once before the first push (repo name, public or private, platform, project/site name).

## 0. Before anything: is this safe to make public?
- A static site on these platforms is reachable by anyone with the link, and a public GitHub repo shows every file. Default the repo to **private** unless the user wants it public.
- Never publish real company or personal data (attendance, names, phone numbers, inventory exports). Tools that process data in the browser are fine to publish **without** the data; ship synthetic samples only.
- If the site is for internal company work, say frankly whether company policy or IT approval is likely needed before hosting it outside the company (see `ops-site-builder.md`).
- **Choose the platform by use, not by habit.** Vercel's free Hobby plan is meant for personal, non-commercial use (re-check its terms at vercel.com/terms and the plans page, and write the date). So:
  - personal or learning site → Vercel Hobby or Cloudflare Pages free;
  - business site or company/internal tool → Cloudflare Pages free (check its current terms) or a paid plan such as Vercel Pro, or the company's own platform (SharePoint/Microsoft 365) when the tool is internal.
  Say which applies and why; mark anything not checked as "not verified".

## 1. Build and test locally
- Real content first: if the site needs business facts the user has not given (menu, prices, address, hours, phone, licences), ask for them in one message before building, or build with clearly marked placeholders and do not publish until they are replaced. Never invent business facts.
- Build the complete site with all its files. Unless the user asks otherwise: **Arabic RTL first, mobile-first responsive**, English where needed, visible version number.
- Run the checks and fix until clean:
  - `sitecheck/html_health.py` on every page (no Critical/High left);
  - `sitecheck/browser_check.py` on each page, phone and desktop (no console/page errors, no horizontal overflow);
  - `sitecheck/compare_outputs.py` for any tool that calculates (PASS against the calculators);
  - **`sitecheck/secrets_scan.py` on the project folder: must not be BLOCK**; every REVIEW item confirmed as meant to be public or removed.
- Make a clean **publish folder** that contains only the files meant to go online (no data files, no notes, no tests with real data). Run the secrets scan on that folder. Add `.gitignore` (`templates/gitignore.txt`), a short README and a `CHANGELOG.md` there; never edit the user's original folder for publishing. Release-kit extras (backup/restore, feedback log, user guide) are recommended, not required, for a publish-only request.

## 2. Put it on GitHub (official connection only)
- If no connection exists yet, send one message that does both: the exact connection steps and the confirmation questions (repo name, private/public, platform), then stop.
- Use the session's official GitHub access: the GitHub connector, or the `gh` CLI / git with the user's own sign-in. If none is connected or signed in, **stop** and tell the user exactly what to do (connect GitHub in Claude's connectors, or sign in), then continue after they confirm. Never ask for a password, token or key in chat.
- Create a new repository named after the project (kebab-case), private by default, and push all site files. Never push files flagged by the secrets scan.

## 3. Connect to Vercel (fallback: Cloudflare Pages)
- Preferred: the official Vercel connector or Vercel's GitHub integration (import the repo in the Vercel dashboard). If Vercel is unavailable or the user cannot use it, use Cloudflare Pages connected to the same repo.
- Framework preset: "Other"/static for plain HTML; the build command and output folder only if the project has a build step.
- If a sign-in, GitHub app installation or permission approval appears, **stop**, tell the user exactly which button to press, and continue after they approve. Where Claude can open the platform in the user's browser, it may do the clicks with the user watching, never typing credentials for them.
- Secrets (if any backend) go only into the platform's environment variables, set by the user.

## 4. Deploy and wait
- Trigger the deployment from the repo (push or "Deploy"), and wait until the platform reports success.
- If it fails: read the build/deploy log, find the cause (missing file, wrong output folder, build error, case-sensitive path), fix it in the repo, push again. Repeat until it succeeds or a blocker needs the user.

## 5. Verify the live site before saying it is published
- Open the live link (the session browser, the user's browser via Claude in Chrome, or `browser_check.py` on the URL if the workspace network allows it).
- Check on phone and desktop: every page loads, internal links and images work, layout and RTL are correct, no console errors, the main action works (for tools: run the synthetic test file and compare with the expected result).
- If the live link cannot be opened from here, say so plainly and give the user a short checklist to confirm; do not call it published and verified.

## 6. Hand over (`templates/publish-record.md`)
- The live link, ready to share.
- The GitHub repository link.
- A short summary of what was published (pages, version, platform, public/private).
- Verification results (Pass / Fail / Not run per check), and what was not verified.
- How to update (edit → push → automatic redeploy), and how to roll back (redeploy the previous deployment in the platform, or revert the commit).
- Record it in the project memory file and the changelog.

## Rules
- Never ask for passwords, API keys or tokens in chat; official connections and the user's own sign-in only.
- Stop at any sign-in or permission step, tell the user exactly what to do, continue after they approve.
- Never claim the site is published before opening the link and verifying it.
- On failure, read the log, fix the cause, try again.
- Custom domains and DNS changes need a separate explicit request; give the exact records to add and let the user apply them.
