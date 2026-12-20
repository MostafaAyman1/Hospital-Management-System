# Test Report — regression suite (Milestone 6)

Automated with `tests/regression_test.py`. It drives the application over HTTP and checks the database. Every run starts from the seed database plus the migrations of that revision.

| Revision | Passed |
|---|---|
| v0-baseline | 14/26 |
| m3 | 27/36 |
| v1.0 | 36/36 |

| TC | Test case (expected result) | Baseline | m3 | v1.0 | Actual (v1.0) |
|---|---|---|---|---|---|
| TC-02 | Patient login with valid credentials | PASS | PASS | PASS | landed on admin-panel.php |
| TC-02b | Patient login with wrong password is rejected | PASS | PASS | PASS | Invalid Username or Password. Try Again! |
| TC-03 | Doctor login with valid credentials | PASS | PASS | PASS | landed on doctor-panel.php |
| TC-04 | Admin login with valid credentials | PASS | PASS | PASS | landed on admin-panel1.php |
| TC-01 | New patient registration opens the dashboard | PASS | PASS | PASS | landed on admin-panel.php |
| TC-01b | Registration with an already-registered email is refused (MR-07) | FAIL | PASS | PASS | 1 account(s) with ram@gmail.com |
| TC-05 | Booking right after registration succeeds and stores the right pid (MR-01) | FAIL | PASS | PASS | Your appointment successfully booked / row for pid 13: ['14', '1', '1'] |
| TC-06 | Patient books a free future slot | PASS | PASS | PASS | Your appointment successfully booked |
| TC-07 | Second patient cannot double-book the same active slot | PASS | PASS | PASS | This slot is already booked. You can join the waiting list and you will get the slot automatically if it is cancelled. |
| TC-08 | A cancelled slot can be booked again (MR-02) | FAIL | PASS | PASS | Your appointment successfully booked |
| TC-09 | Appointment history is per patient, not per name (MR-03) | FAIL | PASS | PASS | only own rows |
| TC-10 | Patient cancels own appointment | PASS | PASS | PASS | Your appointment successfully cancelled |
| TC-11 | Patient cannot cancel another patient's appointment (MR-05) | FAIL | PASS | PASS | victim appointment 12 userStatus=1 |
| TC-11b | Doctor cannot cancel another doctor's appointment (MR-05) | FAIL | PASS | PASS | Tiwary's appointment 13 doctorStatus=1 |
| TC-13 | Passwords are not stored in plain text (MR-09) | FAIL | FAIL | PASS | stored value starts with '$2y$' |
| TC-14 | Booking a past date is rejected | PASS | PASS | PASS | Select a time or date in the future! |
| TC-15 | Admin panel requires admin login (MR-04) | FAIL | PASS | PASS | redirected to index.php |
| TC-15b | Doctor panel requires doctor login (MR-04) | FAIL | PASS | PASS | redirected to index.php |
| TC-15c | Patient cannot open the admin panel | FAIL | PASS | PASS | ended on index.php |
| TC-16 | Delete-doctor button honours the confirmation dialog (MR-06) | FAIL | PASS | PASS | name="docsub1" value="Delete Doctor" class="btn btn-primary" onclick="return confirm('do you really want to de |
| TC-16b | Admin can add and delete a doctor | PASS | PASS | PASS | added=True deleted=True |
| TC-16c | New doctor can log in with the password set by admin | PASS | PASS | PASS | landed on doctor-panel.php |
| TC-17 | Doctor writes a prescription that the patient can see | PASS | PASS | PASS | appointment 18 |
| TC-18 | Patient downloads the bill PDF for a prescribed appointment | FAIL | FAIL | PASS | application/pdf |
| TC-19 | Doctor search by patient contact returns only own patients | PASS | PASS | PASS | found William |
| TC-19b | Logout ends the session | PASS | PASS | PASS | after logout ended on index1.php |
| TC-20 | Full slot offers 'Join waiting list' instead of a dead end (AC-1) | n/a | FAIL | PASS | This slot is already booked. You can join the waiting list and you will get the slot automatically if it is cancelled. |
| TC-21 | Patient joins the waiting list of a full slot | n/a | FAIL | PASS | You joined the waiting list. Your position: #1 |
| TC-22 | Duplicate waiting-list request is refused (AC-2) | n/a | FAIL | PASS | You are already on the waiting list for this slot. |
| TC-23 | Slot holder cannot join their own slot's waiting list (AC-2) | n/a | PASS | PASS | You already have this appointment. |
| TC-24 | Joining a free slot is refused — book it instead (AC-3) | n/a | PASS | PASS | This slot is free - please book it directly. |
| TC-25 | Invalid action: not logged in / past date / unknown doctor is refused (AC-3) | n/a | PASS | PASS | 0 invalid entries stored |
| TC-26 | Cancellation promotes the first waiting patient (FIFO) (AC-4) | n/a | FAIL | PASS | alia appt=['20', '1', '1'] list=[['2', 'promoted'], ['7', 'waiting']] |
| TC-27 | Promoted patient sees the new status; next in line sees position 1 (AC-6) | n/a | FAIL | PASS | statuses rendered |
| TC-28 | Doctor cancellation also promotes; empty list frees the slot (AC-4, AC-5) | n/a | FAIL | PASS | nancy promoted=True, slot free for kenny=True |
| TC-29 | Patient can leave the waiting list; admin sees all entries (AC-6, AC-7) | n/a | FAIL | PASS | status=left |

**Unresolved defects:** none open. Known limitations are listed in the final report, §5.
