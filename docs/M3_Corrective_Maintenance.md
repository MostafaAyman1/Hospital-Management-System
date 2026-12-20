# Milestone 3 — Corrective Maintenance

**System:** Hospital Management System · **Team:** Mostafa Ayman (372) · Ziad Hytham (308)
**Revision range:** `m2` → `m3`. There is one commit per defect, and each commit message starts with its MR ID.

## Summary

| MR | Defect | Severity | Commit | Verified by | Status |
|---|---|---|---|---|---|
| MR-01 | New patient has no `pid` after registration, so the first booking fails | High | `MR-01: store new patient's pid…` | TC-05 | Fixed |
| MR-02 | A cancelled appointment blocks its slot forever | High | `MR-02: ignore cancelled appointments…` | TC-08 | Fixed |
| MR-03 | Appointment history is selected by name, so it leaks between namesakes | High | `MR-03: select appointment history by patient id…` | TC-09 | Fixed |
| MR-04 | Admin and doctor panels open without login | Critical | `MR-04: require login…` | TC-15, TC-15b, TC-15c | Fixed |
| MR-05 | Anyone can cancel any appointment by changing the ID in the URL | High | `MR-05: only allow cancelling your own…` | TC-11, TC-11b | Fixed |
| MR-06 | "Delete doctor" ignores Cancel in the confirm dialog | Medium | `MR-06: honour Cancel…` | TC-16 | Fixed |
| MR-07 | Duplicate email registration locks both accounts | Medium | `MR-07: refuse registration…` | TC-01b | Fixed |

The guide asks for at least three defects. We fixed seven, because MR-04 and MR-05 are security defects that had to be closed before the waiting list (M5) adds more ways to change appointments.

---

## Defect report MR-01 — registration does not keep the patient id

- **Steps to reproduce:**
  1. Open `index.php` and register a new patient.
  2. On the dashboard, book any free future slot.
- **Expected behaviour:** "Your appointment successfully booked", and the appointment belongs to the new patient.
- **Actual behaviour (baseline):** PHP fatal error *"You have an error in your SQL syntax … near ','Test'…"*. The `INSERT` contains an empty value where `pid` should be.
- **Root cause:** `func2.php` set `$_SESSION['pid'] = $row['pid']`, but `$row` was never assigned. It ran a `select * from patreg` and never fetched a row, so `pid` was empty.
- **Fix:** `$_SESSION['pid'] = mysqli_insert_id($con);` right after the insert, plus `exit` after the redirect. The unused query was removed.
- **Changed files:** `func2.php`

![MR-01 before — booking right after registration fails](screenshots/m3/mr01_before.png)
![MR-01 after — booking succeeds](screenshots/m3/mr01_after.png)

## Defect report MR-02 — cancelled slot stays blocked

- **Steps to reproduce:**
  1. Patient A books Kumar for date D at 12:00.
  2. Patient A cancels it.
  3. Patient B tries to book Kumar for date D at 12:00.
- **Expected behaviour:** Patient B's booking succeeds, because the slot is free again.
- **Actual behaviour (baseline):** *"We are sorry to inform that the doctor is not available in this time or date."*
- **Root cause:** The availability query `select apptime from appointmenttb where doctor=… and appdate=… and apptime=…` counts *every* row, including rows where `userStatus=0` or `doctorStatus=0`.
- **Fix:** Add `and userStatus='1' and doctorStatus='1'` so that only active appointments block a slot.
- **Changed files:** `admin-panel.php`

![MR-02 before](screenshots/m3/mr02_before.png)
![MR-02 after](screenshots/m3/mr02_after.png)

## Defect report MR-03 — history selected by name

- **Steps to reproduce:**
  1. Ram Kumar (pid 1) has appointments.
  2. Register a second patient also named "Ram Kumar" with a different email.
  3. Open that patient's Appointment History.
- **Expected behaviour:** The history is empty.
- **Actual behaviour (baseline):** The first Ram Kumar's appointments are listed, with working **Cancel** buttons.
- **Root cause:** `select … from appointmenttb where fname='$fname' and lname='$lname'`.
- **Fix:** `where pid='$pid'`.
- **Changed files:** `admin-panel.php`

![MR-03 before](screenshots/m3/mr03_before.png)
![MR-03 after](screenshots/m3/mr03_after.png)

## Defect report MR-04 — dashboards without authentication

- **Steps to reproduce:** In a new browser with no login, open `http://localhost/hms/admin-panel1.php`.
- **Expected behaviour:** Redirect to the login page.
- **Actual behaviour (baseline):** The full admin panel opens: all patients' contacts and passwords, and the add/delete doctor forms work. `doctor-panel.php` also opens and fills the page with PHP warnings.
- **Root cause:**
  - No page checks the session.
  - The admin login stored only `$_SESSION['username']`, which is the same key the patient login uses, so it could not tell the roles apart.
- **Fix:**
  - New `include/session.php` with `require_patient()`, `require_doctor()` and `require_admin()`. They are called at the top of the patient panel, doctor panel and admin panel, and in `prescribe.php`, `search.php` and the four admin search pages.
  - The admin login also sets `$_SESSION['admin']`.
  - `<!DOCTYPE html>` was moved below the PHP block so the redirect header can still be sent.
- **Changed files:** `include/session.php` (new), `admin-panel.php`, `admin-panel1.php`, `doctor-panel.php`, `prescribe.php`, `search.php`, `appsearch.php`, `patientsearch.php`, `doctorsearch.php`, `messearch.php`, `func3.php`

![MR-04 before — admin panel without login](screenshots/m3/mr04_before.png)
![MR-04 after — redirected to login](screenshots/m3/mr04_after.png)

## Defect report MR-05 — cancel any appointment (IDOR)

- **Steps to reproduce:** Log in as patient Ram and open `admin-panel.php?ID=<William's appointment>&cancel=update`.
- **Expected behaviour:** Nothing happens to William's appointment.
- **Actual behaviour (baseline):** "Your appointment successfully cancelled", and William's appointment now shows *Cancelled by You*. The same works for doctors via `doctor-panel.php`.
- **Root cause:** `update appointmenttb set userStatus='0' where ID = '$_GET[ID]'` has no owner condition.
- **Fix:**
  - Add `and pid = <session pid>` for patients and `and doctor = <session doctor>` for doctors.
  - Cast the ID to an integer.
  - Show the success message only if exactly one row changed.
- **Changed files:** `admin-panel.php`, `doctor-panel.php`

## Defect report MR-06 — delete-doctor confirmation ignored

- **Steps to reproduce:** Admin → Delete Doctor → enter `ashok@gmail.com` → press **Cancel** in the dialog.
- **Expected behaviour:** The doctor is kept.
- **Actual behaviour (baseline):** The doctor is deleted.
- **Root cause:** `onclick="confirm('…')"`: the return value of `confirm()` is discarded, so the form always submits.
- **Fix:** `onclick="return confirm('…')"`.
- **Changed files:** `admin-panel1.php`

## Defect report MR-07 — duplicate email registration

- **Steps to reproduce:** Register a new patient with `ram@gmail.com`, which is already registered.
- **Expected behaviour:** The registration is refused with a message.
- **Actual behaviour (baseline):** A second account is created. Logging in with `ram@gmail.com` now returns 2 rows, so `mysqli_num_rows($result)==1` is false and **both** accounts are locked out.
- **Root cause:** No uniqueness check in `func2.php` and no UNIQUE constraint on `patreg.email`.
- **Fix:**
  - An application check with a clear message.
  - `db/migrations/003_unique_patient_email.sql` adds a UNIQUE index, so the rule also holds at the database level.
- **Changed files:** `func2.php`, `db/migrations/003_unique_patient_email.sql` (new)

---

## Test results

The regression suite (`tests/regression_test.py`) was run against the untouched baseline and against the `m3` revision. Each run starts from a fresh database.

| Run | Result | Report |
|---|---|---|
| Baseline `v0-baseline` | **14 / 26 passed**. Every M3 target fails: TC-01b, TC-05, TC-08, TC-09, TC-11, TC-11b, TC-15, TC-15b, TC-15c, TC-16 | `docs/test-results/m3-baseline.md` |
| After fixes `m3` | **27 / 36 passed**. **All M3 targets pass.** The 9 remaining failures are features of later milestones: TC-13 hashing (M4), TC-18 PDF on PHP 8 (MR-15), TC-20…29 waiting list (M5) | `docs/test-results/m3-after.md` |

## Regression check of affected features

| Feature | Check | Result |
|---|---|---|
| Patient / doctor / admin login | TC-02, TC-03, TC-04 | Pass |
| Registration | TC-01 | Pass |
| Booking, double booking, past date | TC-06, TC-07, TC-14 | Pass |
| Cancel own appointment | TC-10 | Pass |
| Prescription and bill PDF | TC-17, TC-18 | Pass |
| Doctor search, logout | TC-19, TC-19b | Pass |
