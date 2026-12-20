# Milestone 2 — Maintenance Assessment and Planning

**System:** Hospital Management System · **Team:** Mostafa Ayman (372) · Ziad Hytham (308)
**Assessed revision:** `v0-baseline` (upstream `777fda4`)

## 1. How the assessment was done

- **Code inspection** of all 25 application PHP files: we read every SQL statement, session access and form handler.
- **Exploratory testing** on XAMPP 8.2 / PHP 8.2 with the seed data. We used three browsers (Chrome, Edge, and Chrome's mobile emulation at 375 px) and the three roles.
- Each finding was **reproduced** before it was logged. Evidence is in `docs/screenshots/m2/` and in the "Evidence" column below.

## 2. Issue inventory

| Category | Count | Examples |
|---|---|---|
| Functional defects | 7 | registration loses `pid`; cancelled slot stays blocked; history keyed by name; delete-doctor confirm ignored |
| Security defects | 4 | admin panel without login; cancel any appointment by ID (IDOR); SQL injection everywhere; plain-text passwords |
| Code smells | 6 | DB connection copied into 15+ files; three copies of `display_admin_panel()` (~150 lines each); dead handlers for a non-existent `payment` column; links to 4 missing files; misleading file names (`admin-panel.php` is the patient panel); HTML, SQL and logic mixed in one file |
| Usability | 4 | name fields block the Tab key; no doctor filter by specialization; booked slots are still offered; failures shown only as `alert()` boxes |
| Compatibility | 3 | Bootstrap 4.0.0-**beta** from CDN; dashboards are not usable at phone width; PHP 8 "Undefined array key" warnings when a page is opened without a session |

## 3. Maintenance request log

Status values: *Open → In progress → Fixed → Verified*. Severity: Critical / High / Medium / Low.

| ID | Description | Evidence (reproduction) | Category | Severity / Priority | Owner | Target | Status |
|---|---|---|---|---|---|---|---|
| MR-01 | After a new patient registers, `$_SESSION['pid']` is not set (`func2.php` reads `$row['pid']` from an undefined `$row`). Booking right after registration fails and the patient sees an error alert. | Register → book any slot → "Unable to process your request" (`func2.php:22-26`) | Corrective | High / P1 | Mostafa | M3 | Open |
| MR-02 | A cancelled appointment still blocks its slot. The availability query ignores `userStatus` / `doctorStatus`, so nobody can book the slot again. | Book Ganesh, tomorrow 10:00 → cancel → book the same slot → "doctor is not available" (`admin-panel.php:42`) | Corrective | High / P1 | Mostafa | M3 | Open |
| MR-03 | Patient appointment history is selected by `fname` + `lname`, not by `pid`. Two patients with the same name see each other's appointments and can cancel them. | Register a second "Ram Kumar" → his history shows Ram's appointments (`admin-panel.php:472`) | Corrective | High / P1 | Mostafa | M3 | Open |
| MR-04 | `admin-panel1.php` (admin) and `doctor-panel.php` (doctor) have no login check. Opening the URL directly lets anyone list patients and add or delete doctors. | Fresh browser → `/admin-panel1.php` → full admin panel shown | Corrective (security) | Critical / P1 | Mostafa | M3 | Open |
| MR-05 | Cancel uses `ID` from the URL without an ownership check (IDOR). Any logged-in patient or doctor can cancel anyone's appointment. | As patient Ram, open `admin-panel.php?ID=12&cancel=update` → William's appointment is cancelled | Corrective (security) | High / P1 | Mostafa | M3 | Open |
| MR-06 | "Delete Doctor" ignores the confirmation dialog. The button uses `onclick="confirm(...)"` without `return`, so pressing **Cancel** still deletes the doctor. | Admin → Delete Doctor → Cancel → doctor removed (`admin-panel1.php:535`) | Corrective | Medium / P2 | Ziad | M3 | Open |
| MR-07 | Registration accepts an email that is already registered. Afterwards, login with that email matches 2 rows and always fails (`mysqli_num_rows == 1`). | Register again with `ram@gmail.com` → both accounts can no longer log in | Corrective | Medium / P2 | Ziad | M3 | Open |
| MR-08 | All SQL is built by string concatenation of `$_POST` / `$_GET` values (SQL injection). A `'` in a name also breaks queries. | Patient login with email `' or '1'='1' -- ` succeeds | Preventive (security) | Critical / P2 | Mostafa | M5 | Open |
| MR-09 | Passwords are stored in plain text, and the admin "Doctor List" shows every password. | Admin → Doctor List shows the Password column | Perfective (security) | High / P2 | Mostafa | M4 | Open |
| MR-10 | Dashboards are not responsive. At 375 px the tables overflow, the side menu takes the full width, and the booking form is cut off. | Chrome device toolbar 375×812 (screenshot `m2/mobile_before.png`) | Adaptive | Medium / P2 | Ziad | M4 | Open |
| MR-11 | Front-end depends on **Bootstrap 4.0.0-beta** (pre-release, 2017) and jQuery slim 3.2.1. PHP 8 prints "Undefined array key" warnings on pages opened without a session. | View source; PHP warnings in Apache log | Adaptive | Medium / P3 | Ziad | M4 | Open |
| MR-12 | Booking form usability: booked times are still offered (the patient only finds out after submitting); after changing the specialization a doctor of another specialization stays selected though hidden; the fee lookup `querySelector([value=${name}])` throws for doctor names with a space, leaving the fee empty; past dates can be picked. | Choose Kumar + a booked date → 10:00 offered → submit → "doctor is not available" | Perfective | Medium / P2 | Ziad | M4 | Open |
| MR-13 | Duplicated and dead code: `mysqli_connect` repeated in every file; `display_admin_panel()` copied 3 times; dead `update_data` / `doc_sub` handlers; links to missing pages. | `grep -c mysqli_connect *.php` → 22 occurrences | Preventive | Medium / P3 | Mostafa | M5 | Open |
| **MR-14** | **Waiting list (new requirement).** When a doctor's slot is already booked, a patient can join a waiting list. When the appointment is cancelled, the first eligible waiting patient is booked automatically and sees the new status. | Requirement from project guide (Milestone 5) | Perfective (enhancement) | High / P1 | Mostafa + Ziad | M5 | Open |

## 4. Impact analysis matrix

| MR | Affected modules / files | Data (tables / columns) | Interfaces (UI / session) | Risk | Tests to run |
|---|---|---|---|---|---|
| MR-01 | `func2.php` | `patreg` (read `pid`) | session `pid` | Low: one line, registration path only | TC-01, TC-05 |
| MR-02 | `admin-panel.php` (availability check) | `appointmenttb` (read only) | booking form | Medium: a wrong condition could allow double booking | TC-06, TC-07, TC-08 |
| MR-03 | `admin-panel.php` (history query) | `appointmenttb.pid` | history table | Low | TC-09 |
| MR-04 | `admin-panel1.php`, `doctor-panel.php`, `prescribe.php`, `search.php`; new `include/session.php` | none | redirect to login | Medium: a guard on the wrong key could lock out real users | TC-02, TC-03, TC-04, TC-15 |
| MR-05 | `admin-panel.php`, `doctor-panel.php` (cancel) | `appointmenttb` (UPDATE `WHERE ID AND pid` / `doctor`) | cancel link | Low | TC-10, TC-11 |
| MR-06 | `admin-panel1.php` (delete form) | `doctb` (DELETE) | confirm dialog | Low | TC-16 |
| MR-07 | `func2.php`; `patreg` gets a UNIQUE index on `email` (migration) | `patreg.email` | registration error message | Medium: the migration fails if duplicate rows already exist, so they must be cleaned first | TC-01, TC-01b |
| MR-08 | every file with SQL; new `include/db.php` helper | all tables | none (behaviour must not change) | High: wide change, so it is done module by module with a regression run after each | full regression |
| MR-09 | `func.php`, `func1.php`, `func3.php`, `func2.php`, `admin-panel1.php`; migration script | `password` columns widened to 255, existing passwords re-hashed | login forms, doctor list | High: users are locked out if hashing and verification do not match | TC-02 to TC-04, TC-13 |
| MR-10 / MR-11 | `<head>` of every page; dashboard markup (`table-responsive`, grid classes) | none | all pages | Medium: Bootstrap 4.0 beta → 4.6 has minor class changes | visual check at 375 / 768 / 1366 px, TC-all |
| MR-12 | `admin-panel.php` (booking form JS), `newfunc.php` | `doctb.spec`, `appointmenttb` (read) | booking form | Low | TC-12 |
| MR-13 | all PHP files; new `include/db.php`, `include/appointments.php` | none | none | High: must preserve behaviour, so it is guarded by the regression suite | full regression |
| MR-14 | `admin-panel.php`, `doctor-panel.php`, `admin-panel1.php`, `include/appointments.php`; new table `waitlisttb` | new `waitlisttb`; `appointmenttb` (insert on promotion) | "Join waiting list" button, "My waiting list" tab, admin list | High: concurrency on promotion, so it runs in a DB transaction | TC-20 to TC-29 |

## 5. Prioritised work plan (weeks 5–12)

| Week | Milestone | Work | Owner |
|---|---|---|---|
| 5–6 | M3 Corrective | MR-01, MR-02, MR-03, MR-04, MR-05 | Mostafa |
| 5–6 | M3 Corrective | MR-06, MR-07; regression check; defect reports | Ziad |
| 7–8 | M4 Adaptive | MR-10 / MR-11: Bootstrap 4.6, responsive dashboards, PHP 8 warnings | Ziad |
| 7–8 | M4 Perfective | MR-12: doctor filter + free slots only | Ziad |
| 7–8 | M4 Perfective | MR-09: password hashing | Mostafa |
| 9–10 | M5 Preventive | MR-13 + MR-08: `include/db.php`, `include/session.php`, `include/appointments.php`, prepared statements | Mostafa |
| 9–10 | M5 Enhancement | MR-14 waiting list: back end (Mostafa); UI + edge-case tests (Ziad) | both |
| 11–12 | M6 QA | regression suite, user guide, final report, slides, release `v1.0` | Ziad (lead), Mostafa |

## 6. Acceptance criteria — waiting list (MR-14)

- **AC-1.** If a slot (doctor + date + time) already has an *active* appointment, the booking form does not reject the patient. It offers **"Join waiting list"** instead.
- **AC-2.** A patient cannot join the same slot's waiting list twice. A patient who already holds that slot cannot join its waiting list.
- **AC-3.** Only logged-in patients can join, and only future slots are accepted. Unknown doctors, invalid times and past dates are rejected with a clear message.
- **AC-4.** When the active appointment of a slot is cancelled (by the patient or the doctor), the **earliest** waiting entry (FIFO by `created_at`) becomes a new active appointment. Its status changes to **Promoted**. This happens in one database transaction.
- **AC-5.** If the waiting list is empty, the cancellation behaves exactly as before (the slot becomes free).
- **AC-6.** Patients see their entries with status *Waiting (position n)*, *Promoted*, *Left* or *Expired*. They can leave the list while still *Waiting*.
- **AC-7.** The admin panel lists all waiting-list entries.
- **AC-8.** Existing booking, cancellation, login and admin workflows keep working (regression suite passes).

## 7. Initial test cases

| TC | Workflow | Steps | Expected result |
|---|---|---|---|
| TC-01 | Registration | Register a new patient with valid data | Patient dashboard opens with the patient's name |
| TC-01b | Registration | Register again with an existing email | Clear error; no second account created |
| TC-02 | Login (patient) | `ram@gmail.com / ram123` | Patient dashboard |
| TC-03 | Login (doctor) | `ashok / ashok123` | Doctor dashboard |
| TC-04 | Login (admin) | `admin / admin123` | Admin dashboard |
| TC-05 | Booking after registration | Register → book a future slot | "Appointment successfully booked"; row has the correct `pid` |
| TC-06 | Booking | Book a free future slot | Booked; shown as Active in history |
| TC-07 | Booking conflict | Another patient books the same slot | Rejected (before M5) / waiting list offered (after M5) |
| TC-08 | Re-booking after cancel | Book → cancel → book the same slot | Booking succeeds |
| TC-09 | History isolation | Two patients with the same name | Each sees only their own appointments |
| TC-10 | Cancel (patient) | Cancel own appointment | Status "You cancelled" |
| TC-11 | Cancel IDOR | Open a cancel URL with another patient's ID | Nothing changes; error message |
| TC-12 | Doctor search | Choose a specialization | Only doctors with that specialization listed |
| TC-13 | Password storage | Inspect `patreg.password` after registration | Bcrypt hash, not plain text |
| TC-14 | Past date | Book yesterday's date | Rejected |
| TC-15 | Access control | Open `admin-panel1.php` / `doctor-panel.php` without login | Redirected to the login page |
| TC-16 | Delete doctor | Delete → press Cancel in the dialog | Doctor still exists |
| TC-17 | Prescription | Doctor prescribes for an active appointment | Appears in the patient's prescription list |
| TC-18 | Bill | Patient generates bill for a prescribed appointment | PDF opens with correct fee |
| TC-20…29 | Waiting list | See AC-1 … AC-8; detailed in Milestone 5 | — |
