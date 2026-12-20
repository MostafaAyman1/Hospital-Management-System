# Regression run: m3-after

Date: 2026-12-20 22:40 · Base URL: http://localhost:8080/hms-m3 · Git revision: f21d71e

**Result: 27/36 passed**

| TC | Test | Result | Actual / detail |
|---|---|---|---|
| TC-02 | Patient login with valid credentials | PASS | landed on admin-panel.php |
| TC-02b | Patient login with wrong password is rejected | PASS | Invalid Username or Password. Try Again! |
| TC-03 | Doctor login with valid credentials | PASS | landed on doctor-panel.php |
| TC-04 | Admin login with valid credentials | PASS | landed on admin-panel1.php |
| TC-01 | New patient registration opens the dashboard | PASS | landed on admin-panel.php |
| TC-01b | Registration with an already-registered email is refused (MR-07) | PASS | 1 account(s) with ram@gmail.com |
| TC-05 | Booking right after registration succeeds and stores the right pid (MR-01) | PASS | Your appointment successfully booked / row for pid 13: ['14', '1', '1'] |
| TC-06 | Patient books a free future slot | PASS | Your appointment successfully booked |
| TC-07 | Second patient cannot double-book the same active slot | PASS | We are sorry to inform that the doctor is not available in this time or date. Please choose different time or date! |
| TC-08 | A cancelled slot can be booked again (MR-02) | PASS | Your appointment successfully booked |
| TC-09 | Appointment history is per patient, not per name (MR-03) | PASS | only own rows |
| TC-10 | Patient cancels own appointment | PASS | Your appointment successfully cancelled |
| TC-11 | Patient cannot cancel another patient's appointment (MR-05) | PASS | victim appointment 12 userStatus=1 |
| TC-11b | Doctor cannot cancel another doctor's appointment (MR-05) | PASS | Tiwary's appointment 13 doctorStatus=1 |
| TC-13 | Passwords are not stored in plain text (MR-09) | FAIL | stored value starts with 'plai' |
| TC-14 | Booking a past date is rejected | PASS | Select a time or date in the future! |
| TC-15 | Admin panel requires admin login (MR-04) | PASS | redirected to index.php |
| TC-15b | Doctor panel requires doctor login (MR-04) | PASS | redirected to index.php |
| TC-15c | Patient cannot open the admin panel | PASS | ended on index.php |
| TC-16 | Delete-doctor button honours the confirmation dialog (MR-06) | PASS | name="docsub1" value="Delete Doctor" class="btn btn-primary" onclick="return confirm('do you really want to de |
| TC-16b | Admin can add and delete a doctor | PASS | added=True deleted=True |
| TC-16c | New doctor can log in with the password set by admin | PASS | landed on doctor-panel.php |
| TC-17 | Doctor writes a prescription that the patient can see | PASS | appointment 18 |
| TC-18 | Patient downloads the bill PDF for a prescribed appointment | FAIL | text/html; charset=UTF-8 |
| TC-19 | Doctor search by patient contact returns only own patients | PASS | found William |
| TC-19b | Logout ends the session | PASS | after logout ended on index1.php |
| TC-20 | Full slot offers 'Join waiting list' instead of a dead end (AC-1) | FAIL | We are sorry to inform that the doctor is not available in this time or date. Please choose different time or date! |
| TC-21 | Patient joins the waiting list of a full slot | FAIL | Bill Paid Successfully |
| TC-22 | Duplicate waiting-list request is refused (AC-2) | FAIL | Bill Paid Successfully |
| TC-23 | Slot holder cannot join their own slot's waiting list (AC-2) | PASS |  |
| TC-24 | Joining a free slot is refused — book it instead (AC-3) | PASS | Bill Paid Successfully |
| TC-25 | Invalid action: not logged in / past date / unknown doctor is refused (AC-3) | PASS | 0 invalid entries stored |
| TC-26 | Cancellation promotes the first waiting patient (FIFO) (AC-4) | FAIL | alia appt=None list=[] |
| TC-27 | Promoted patient sees the new status; next in line sees position 1 (AC-6) | FAIL | statuses rendered |
| TC-28 | Doctor cancellation also promotes; empty list frees the slot (AC-4, AC-5) | FAIL | error: 'NoneType' object is not subscriptable |
| TC-29 | Patient can leave the waiting list; admin sees all entries (AC-6, AC-7) | FAIL | error: list index out of range |
