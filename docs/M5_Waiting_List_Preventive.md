# Milestone 5 — Waiting List and Preventive Maintenance

**System:** Hospital Management System · **Team:** Mostafa Ayman (372) · Ziad Hytham (308)
**Revision range:** `m4` → `m5`

## 1. Waiting-list feature (MR-14)

### Defined behaviour

| Situation | Behaviour |
|---|---|
| Patient books a slot (doctor + date + time) that has an active appointment | Booking is refused with a clear message, and a **"Join waiting list"** button is shown for that exact slot |
| Patient joins | A `waitlisttb` row is created with status `waiting`. The message shows the position: "Your position: #n" |
| Duplicate request (same patient, same slot, still waiting) | Refused: "You are already on the waiting list for this slot". It is also enforced by a UNIQUE key on active entries |
| Patient already holds that slot | Refused: "You already have this appointment" |
| Slot is free | Refused: "This slot is free - please book it directly" |
| Not logged in, past date, unknown doctor, time not in the slot list | Refused (login redirect or validation message) |
| Appointment is cancelled by the patient **or** the doctor | In one DB transaction the cancellation is saved, the **earliest** waiting entry (FIFO by `created_at`, then `wid`) becomes a new active appointment, and its status becomes `promoted` |
| Cancellation with an empty waiting list | The slot simply becomes free, exactly as before |
| Waiting entry whose slot time has passed | Marked `expired` automatically (`expire_waitlist()` runs when the patient or admin panel loads) |
| Patient leaves the list | Status becomes `left`; only the owner can do this, and only while `waiting` |
| Status display | *Waiting (position #n)*, *Promoted - appointment booked*, *Left the list*, *Expired* in the patient's **My Waiting List** tab; the admin sees every entry in the **Waiting List** tab |

### Data validation, enrollment limits and access control

- **Capacity ("enrollment limit"):** a doctor slot holds exactly one active appointment. This is checked in PHP (`slot_holder()`) **and** enforced by a new UNIQUE key `uq_active_slot` on a generated column of `appointmenttb`, so two simultaneous bookings cannot both succeed.
- **Fee:** taken from `doctb.docFees`. Before this change, the `docFees` value posted by the browser was trusted.
- **Ownership:**
  - Patients cancel only appointments where `pid` matches their session.
  - Doctors cancel only appointments where `doctor` matches their session.
  - Patients leave only their own waiting entries.
  - All of these pages require the right role (`include/session.php`).

### Design

![Booking data flow with the waiting list](diagrams/booking_flow_final.png)

![Entities after M5 (new waitlisttb)](diagrams/erd_final.png)

### Demonstration

1. Ram books Dr. Abbis for D+2 at 10:00.
2. Alia tries the same slot and is offered the waiting list:

   ![](screenshots/m5/wl_01_full_offer.png)

3. Alia joins and is at position #1:

   ![](screenshots/m5/wl_02_joined.png)

4. Nancy joins as #2:

   ![](screenshots/m5/wl_03_nancy_position2.png)

5. Ram cancels. The slot is given to the next patient on the waiting list:

   ![](screenshots/m5/wl_04_cancel_promotes.png)

6. Alia's waiting list shows *Promoted*, and her history shows the active appointment:

   ![](screenshots/m5/wl_05_alia_promoted.png)
   ![](screenshots/m5/wl_06_alia_history.png)

7. The admin sees all entries:

   ![](screenshots/m5/wl_07_admin_list.png)

## 2. Preventive refactoring (MR-13, MR-08)

### Before

- `mysqli_connect('localhost','root','','myhmsdb')` appeared **22 times** in 11 files.
- Booking and cancellation SQL was written inline in `admin-panel.php` (patient) and again in `doctor-panel.php` (doctor). A change to the cancellation rules, such as promoting the waiting list, would have had to be written twice.
- `func.php`, `func2.php` and `func3.php` each carried a 150-line copy of `display_admin_panel()` that nothing called.
- Dead `update_data` handlers updated a column that does not exist and redirected to a missing page.
- Request values were concatenated into SQL.

### After

| New module | Responsibility |
|---|---|
| `include/db.php` | One connection (settings overridable by environment variables), one timezone, `db_all / db_one / db_exec` helpers with `?` placeholders, `e()` for HTML escaping |
| `include/session.php` | Role guards `require_patient / require_doctor / require_admin` (added in M3) |
| `include/appointments.php` | `validate_slot`, `slot_holder`, `book_appointment`, `cancel_appointment`, `promote_from_waitlist`, `join_waitlist`, `leave_waitlist`, `patient_waitlist`, `all_waitlist`, `expire_waitlist` |

![Module structure after refactoring](diagrams/architecture_final.png)

**Behaviour preserved.** The full regression suite (TC-01…TC-19) passes before and after the refactoring commits.

| Metric | Before (`m4`) | After (`m5`) |
|---|---|---|
| `mysqli_connect` call sites (application code) | 24 | 1 (`include/db.php`) |
| Lines in `func.php` + `func1.php` + `func2.php` + `func3.php` + `newfunc.php` | 831 | 167 |
| Places that implement "cancel appointment" | 2 | 1 (`cancel_appointment()`) |
| Request-driven queries using prepared statements | logins only (since M4) | logins, registration, booking, cancel, waiting list, all searches, delete doctor, prescribe, contact form |

## 3. Edge-case tests

| TC | Edge case | Expected result |
|---|---|---|
| TC-20 | Full slot | "Join waiting list" offered |
| TC-21 | Join a full slot | entry `waiting` |
| TC-22 | Duplicate request | refused, still 1 entry |
| TC-23 | Slot holder tries to join | refused |
| TC-24 | Join a free slot | refused (book directly) |
| TC-25 | Invalid user/action: anonymous, past date, unknown doctor, invalid time | nothing stored |
| TC-26 | Withdrawal (patient cancel) with 2 waiting | first waiting patient promoted, second still waiting |
| TC-27 | Status shown to patients | *Promoted* / *Waiting #1* |
| TC-28 | Doctor cancel promotes; empty waiting list frees the slot | promoted; slot bookable |
| TC-29 | Leave the list; admin overview | `left`; admin tab lists entries |

Results: **all 10 waiting-list tests pass**, and the full suite is 36 / 36 (`docs/test-results/final.md`).
