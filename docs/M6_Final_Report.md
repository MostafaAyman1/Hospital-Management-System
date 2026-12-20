# Final Report — Maintenance of the Hospital Management System

**Course:** Software Maintenance · **Team:** Mostafa Ayman (ID 372, SE3) · Ziad Hytham (ID 308, SE3)
**Release:** tag `v1.0` · **Baseline:** tag `v0-baseline` (upstream `777fda4`)

## 1. Baseline

We inherited "Global Hospitals", an open-source PHP/MySQL hospital management system: about 3,400 lines of procedural PHP, three roles (patient, doctor, admin) and six tables. Milestone 1 documented its setup, features, modules, entities and architecture (`M1_System_Overview.md`).

The project guide describes a course-registration scenario. We mapped it as follows:

- student → patient
- course → doctor time slot
- registration → booking
- withdrawal → cancellation

The waiting list therefore became a waiting list for fully booked doctor slots.

## 2. Issues found

Code inspection and exploratory testing (Milestone 2) produced **14 maintenance requests**:

- 7 functional defects
- 4 security defects
- 6 code smells
- 4 usability issues
- 3 compatibility issues

The regression suite later found a **15th**: the bill PDF was broken on PHP 8.

| Type | MRs |
|---|---|
| Corrective | MR-01 … MR-07 |
| Adaptive | MR-10, MR-11, MR-15 |
| Perfective | MR-09, MR-12, MR-14 (waiting list) |
| Preventive | MR-08, MR-13 |

## 3. Changes

| Milestone | Delivered | Report |
|---|---|---|
| M3 | 7 defects fixed, one commit per defect | `M3_Corrective_Maintenance.md` |
| M4 | Responsive UI, supported front-end stack, PHP 8 fixes, password hashing, clearer booking | `M4_Adaptive_Perfective.md` |
| M5 | Waiting list; shared DB / session / appointment modules; prepared statements | `M5_Waiting_List_Preventive.md` |
| M6 | MR-15 bill PDF fix, regression suite, documentation, release | this report |

The architecture before and after:

![](diagrams/architecture_baseline.png)
![](diagrams/architecture_final.png)

## 4. Impact analysis

Before every change we recorded the affected modules, data, interfaces, risks and tests (`M2_Maintenance_Assessment.md` §4). The highest-risk changes and how we controlled them:

- **Password hashing (MR-09).** Old plain-text passwords are verified once and then rehashed, so no user was locked out.
- **Refactoring (MR-13).** It was done after the regression suite existed, and the suite was run before and after.
- **Waiting-list promotion (MR-14).** It runs in one database transaction with `SELECT … FOR UPDATE`, and a unique key makes double booking impossible even under concurrency.
- **Schema changes.** They are delivered as ordered migration scripts (`db/migrations/003…005`) instead of editing the seed dump, so an existing database can be upgraded.

## 5. Testing

`tests/regression_test.py` drives the real application over HTTP for all three roles. Each run starts from a freshly seeded database, and results are written to `docs/test-results/`.

| Revision | Result |
|---|---|
| `v0-baseline` | 14 / 26 passed. Each failure is a logged defect. |
| `m3` | 27 / 36 passed. All corrective targets pass; the failures are later milestones' features. |
| `v1.0` | **36 / 36 passed** |

The suite covers login (3 roles plus a wrong password), registration (including duplicate email), search, booking, double booking, past dates, cancellation (own and others'), access control, admin add/delete doctor, prescription, bill PDF, logout, and the 10 waiting-list edge cases. See `Test_Report.md` for every case with its expected and actual result.

**Unresolved / known limitations:**

- TCPDF 6.3.5 should be upgraded. MR-15 hides its PHP 8 deprecation notices but does not remove them.
- Admin list pages still use fixed queries without input. They are safe, but not yet moved to `db_all()`.
- There is no email or SMS notification when a waiting patient is promoted; the status is shown in the dashboard.
- Seed accounts keep plain-text passwords until their first login.

## 6. Lessons learned

1. **Build the regression suite first.** Running it on the untouched baseline turned the defect list into evidence (14/26) and found a defect we had missed (MR-15).
2. **Small, traceable commits pay off.** One commit per MR made the before/after evidence and the impact analysis easy to show, and made mistakes easy to fix in isolation. Our own patch tool once dropped a space in a SQL statement; the per-MR commit made it obvious and easy to correct.
3. **Fix security and correctness before adding features.** The waiting list adds new ways to change appointments. Without MR-04/05 (access control and ownership), it would have multiplied the existing holes.
4. **Put rules in one place.** Before MR-13, "cancel" existed twice. The waiting-list promotion only had to be written once because we refactored first.
5. **Legacy environment work is real work.** Long Windows paths, a port conflict on 80, an installer that would not complete, and PHP 8 incompatibilities all took time and are now documented in the setup section.

## 7. Contributions

| Member | Contribution |
|---|---|
| Mostafa Ayman (372) | |
| Ziad Hytham (308) | |

The `git shortlog -sn v0-baseline..v1.0` output is attached in the submission.
