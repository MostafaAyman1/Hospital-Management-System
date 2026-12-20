# Maintenance history

All maintenance requests (MR) are listed in `docs/M2_Maintenance_Assessment.md`. Commit messages start with the MR ID.

## v1.0 — Milestone 6 (final release)

- **MR-15 (adaptive, found by the regression suite):** the bill PDF works on PHP 8. The bundled TCPDF 6.3.5 printed deprecation notices that corrupted the PDF.
- Regression suite extended to 36 test cases; final report, user guide, test report and slides added.

## m5 — Waiting list and preventive maintenance

- **MR-14:**
  - New waiting list for fully booked doctor slots, with FIFO promotion on any cancellation, duplicate prevention, status display, leave action and an admin overview.
  - Race-safe "one active appointment per slot" unique key.
  - The fee now comes from the doctor record.
- **MR-13:** `include/db.php` (one connection instead of 24) and `include/appointments.php` (one booking/cancel implementation); about 660 lines of dead duplicated code removed.
- **MR-08:** prepared statements for all remaining request-driven queries.

## m4 — Adaptive and perfective maintenance

- **MR-10:** responsive dashboards (grid instead of fixed widths, scrollable tables, viewport meta tags).
- **MR-11:**
  - Bootstrap 4.6.2 + jQuery 3.7.1 (SRI-pinned) replace Bootstrap 3.4.1 / 4.0.0-beta / 4.1.1 / 4.3.1.
  - PHP 8 fixes in the search pages.
- **MR-09:** bcrypt password hashing with transparent upgrade on login; passwords no longer displayed.
- **MR-12:** booking form marks booked times, resets the doctor on specialization change, reads the fee reliably and blocks past dates.

## m3 — Corrective maintenance

- **MR-01:** the patient id is kept in the session after registration.
- **MR-02:** cancelled appointments no longer block their slot.
- **MR-03:** appointment history is selected by patient id instead of name.
- **MR-04:** login is required for the patient, doctor and admin pages.
- **MR-05:** users can cancel only their own appointments (IDOR).
- **MR-06:** "Cancel" in the delete-doctor dialog is honoured.
- **MR-07:** duplicate email registration is refused (plus a unique index).

## m1 / m2 — Baseline and assessment

- System overview, architecture and ERD diagrams, maintenance request log, impact analysis, plan and the regression suite.

## v0-baseline

- Upstream commit `777fda4` from kishan0725/Hospital-Management-System, unmodified.
