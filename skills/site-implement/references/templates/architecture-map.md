# Template: Architecture and state/data-flow map

Access basis: public observation only / owner-authorized source (say which; list files read, secrets redacted).

## One-page architecture map
| Layer | Component (file / boundary) | Responsibility | Owner | Evidence | Status (Verified / Unknown) |
|---|---|---|---|---|---|
| Entry point | | | | | |
| Routes / components | | | | | |
| State | | | | | |
| Validation / business rules | | | | | |
| Storage or approved interfaces | | | | | |
| Exports / outputs | | | | | |
| Deployment | | | | | |

## Data owners and trust boundaries
| Data | Source of truth | Who can read / write | Crosses a trust boundary? | Retention |
|---|---|---|---|---|

## Flow traces
**Normal flow:** step → component → state change → visible result (mark Verified / Unknown per step)
**Failure flow:** trigger → where it is (or is not) caught → what the user sees → what is logged

## Smallest change points
| Defect / change | Responsible file or boundary (only if evidence supports it) | Change | Regression risk | Test |
|---|---|---|---|---|

## Migration note (when a change crosses a contract)
Contract affected · old → new · who depends on it · compatibility plan · backup · rollback
