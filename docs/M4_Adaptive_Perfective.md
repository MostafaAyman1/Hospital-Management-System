# Milestone 4 — Adaptive and Perfective Maintenance

**System:** Hospital Management System · **Team:** Mostafa Ayman (372) · Ziad Hytham (308)
**Revision range:** `m3` → `m4`

## Summary of changes

| MR | Type | Change | Documented user need | Commit |
|---|---|---|---|---|
| MR-10 | **Adaptive** | Responsive dashboards: grid classes instead of fixed widths, scrollable tables, viewport meta tags | Patients book from their phones. At 375 px the baseline dashboard was 950 px wide, so the booking form and tables were cut off | `MR-10: responsive dashboards…` |
| MR-11 | **Adaptive** | One supported front-end stack: Bootstrap 4.6.2 + jQuery 3.7.1 (pinned with SRI hashes) instead of Bootstrap 3.4.1 / 4.0.0-beta / 4.1.1 / 4.3.1 mixed on the same pages | Supported browser environment; the beta CSS and JS are unmaintained, and loading two Bootstrap versions together gives inconsistent styling | `MR-11: one supported front-end stack…` |
| MR-11 | **Adaptive** | PHP 8 compatibility in the admin search pages | Searching for a non-existent email printed PHP warnings and never showed "No entries found" | `MR-11: PHP 8 compatibility…` |
| MR-09 | **Perfective** (security) | Passwords stored as bcrypt hashes, verified with `password_verify`, legacy passwords upgraded on next login, password columns removed from admin screens | README "need to work on" item 3; the admin could read every patient's and doctor's password | `MR-09: store passwords as bcrypt…` |
| MR-12 | **Perfective** (usability) | Booking form marks already booked times for the chosen doctor and date, resets the doctor when the specialization changes, blocks past dates, and reads the fee reliably | Patients only learned after submitting that a time was taken, and doctors whose names contain a space never got a fee filled in | `MR-12: show booked times…` |

## MR-10 / MR-11 — Adaptive: responsive and supported front end

**Rationale.** In the baseline, the three dashboards had a fixed `width: 950px` content area and a sidebar limited to `max-width: 25%`, so on a phone the content was wider than the screen. `index.php` and the four search pages had no `<meta name="viewport">`, so phones rendered them as zoomed-out desktop pages. Pages also loaded several Bootstrap versions at once (for example, `index.php` loaded 4.3.1 CSS, 4.1.1 CSS, 4.3.1 JS **and** 3.4.1 JS).

**Change.**

- `tools/m4_frontend.py` replaces every library include with one pinned stack.
- `tools/m4_responsive.py` replaces the fixed widths with `col-12 col-md-3` / `col-12 col-md-9`, wraps all tables in `.table-responsive`, adds the viewport tag and fixes the `-scale=1` typo in `prescribe.php`.

**Impact.**

- 20 pages changed, with no PHP logic touched.
- The risk is Bootstrap class changes between 4.0-beta and 4.6. We checked them visually: tabs, list groups, cards and forms behave the same.

![Before — baseline at 375 × 812](screenshots/m2/mobile_before.png)
![After — m4 at 375 × 812](screenshots/m4/mobile_after.png)

## MR-09 — Perfective: password hashing

**Rationale.** Passwords were stored in plain text and the admin's *Doctor List* and *Patient List* showed them.

**Change.**

- New `include/passwords.php`:
  - `hms_hash_password()` hashes with `password_hash(PASSWORD_DEFAULT)` (bcrypt).
  - `hms_verify_password()` verifies hashes. For legacy plain-text values it compares with `hash_equals()` and then **rehashes on the first successful login**, so no user is locked out and no plain passwords need to be handled in a bulk migration.
- All three logins now select the user by email or username with a prepared statement and verify the password in PHP.
- Registration and "Add doctor" store hashes.
- Migration `004_password_hash.sql` widens the password columns to 255.
- The password columns were removed from the admin lists and search results.

![Before — passwords shown to the admin](screenshots/m2/passwords_visible.png)
![After — password column removed](screenshots/m4/passwords_hidden.png)

## MR-12 — Perfective: clearer booking

**Rationale.** In the baseline:

- The patient picked a time and submitted, and only then learned that the doctor was "not available".
- Changing the specialization hid the doctors of other specializations but **kept a hidden doctor selected**.
- The fee lookup `document.querySelector(\`[value=${name}]\`)` throws a JavaScript error for names with a space (for example "Ahmed Ali"), so the fee stayed empty.

**Change.**

- New `slots.php` returns the booked times for a doctor and date as JSON, for logged-in patients only.
- The form marks those times as *(booked)* and shows a hint such as "2 of 5 times are already booked".
- Changing the specialization resets the doctor.
- The fee is read from the selected `<option>`.
- `min` on the date picker is today.

![Booking form with booked times marked](screenshots/m4/booking_slots.png)

## Testing

- Functional tests: TC-01…TC-19. Registration, withdrawal (cancel) and login still work.
- New checks: TC-13 (hash stored) and TC-16c (a doctor added by the admin can log in with the hashed password).
- Results: the full suite passes on the final revision, **36 / 36** (`docs/test-results/final.md`).
- Visual check at 375 px, 768 px and 1366 px for the patient, doctor and admin dashboards.
