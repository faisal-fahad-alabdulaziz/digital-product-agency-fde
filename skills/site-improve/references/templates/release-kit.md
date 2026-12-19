# Release kit (every change to a tool or site)
1. **Version number** bumped (MAJOR.MINOR.PATCH) and shown on screen and in exports (`sitecheck/snippets/release-kit.js`).
2. **Changelog** entry: what changed, why (root cause or request), who approved.
3. **Backup** of the previous version and of any saved data (backup/restore in the snippet).
4. **Tests** re-run: golden test PASS, health scan with no new High/Critical, browser check without new errors on phone and desktop, Arabic and English.
5. **Rollback** written: trigger, where the previous version is, steps, who decides.
6. **Release note** for users (two or three lines, Arabic and English), and the user guide updated if behaviour changed.
7. **Publish / replace** the copy people use only with the user's approval; one official location, old copies retired.
8. **Project memory** updated.
