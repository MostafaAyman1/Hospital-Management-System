# Regression run: final

Date: 2026-12-20 22:40 · Base URL: http://localhost:8080/hms · Git revision: 77e4e77

**Result: 36/36 passed**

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
| TC-07 | Second patient cannot double-book the same active slot | PASS | This slot is already booked. You can join the waiting list and you will get the slot automatically if it is cancelled. |
| TC-08 | A cancelled slot can be booked again (MR-02) | PASS | Your appointment successfully booked |
| TC-09 | Appointment history is per patient, not per name (MR-03) | PASS | only own rows |
| TC-10 | Patient cancels own appointment | PASS | Your appointment successfully cancelled |
| TC-11 | Patient cannot cancel another patient's appointment (MR-05) | PASS | victim appointment 12 userStatus=1 |
| TC-11b | Doctor cannot cancel another doctor's appointment (MR-05) | PASS | Tiwary's appointment 13 doctorStatus=1 |
| TC-13 | Passwords are not stored in plain text (MR-09) | PASS | stored value starts with '$2y$' |
| TC-14 | Booking a past date is rejected | PASS | Select a time or date in the future! |
| TC-15 | Admin panel requires admin login (MR-04) | PASS | redirected to index.php |
| TC-15b | Doctor panel requires doctor login (MR-04) | PASS | redirected to index.php |
| TC-15c | Patient cannot open the admin panel | PASS | ended on index.php |
| TC-16 | Delete-doctor button honours the confirmation dialog (MR-06) | PASS | name="docsub1" value="Delete Doctor" class="btn btn-primary" onclick="return confirm('do you really want to de |
| TC-16b | Admin can add and delete a doctor | PASS | added=True deleted=True |
| TC-16c | New doctor can log in with the password set by admin | PASS | landed on doctor-panel.php |
| TC-17 | Doctor writes a prescription that the patient can see | PASS | appointment 18 |
| TC-18 | Patient downloads the bill PDF for a prescribed appointment | PASS | application/pdf |
| TC-19 | Doctor search by patient contact returns only own patients | PASS | found William |
| TC-19b | Logout ends the session | PASS | after logout ended on index1.php |
| TC-20 | Full slot offers 'Join waiting list' instead of a dead end (AC-1) | PASS | This slot is already booked. You can join the waiting list and you will get the slot automatically if it is cancelled. |
| TC-21 | Patient joins the waiting list of a full slot | PASS | You joined the waiting list. Your position: #1 |
| TC-22 | Duplicate waiting-list request is refused (AC-2) | PASS | You are already on the waiting list for this slot. |
| TC-23 | Slot holder cannot join their own slot's waiting list (AC-2) | PASS | You already have this appointment. |
| TC-24 | Joining a free slot is refused — book it instead (AC-3) | PASS | This slot is free - please book it directly. |
| TC-25 | Invalid action: not logged in / past date / unknown doctor is refused (AC-3) | PASS | 0 invalid entries stored |
| TC-26 | Cancellation promotes the first waiting patient (FIFO) (AC-4) | PASS | alia appt=['20', '1', '1'] list=[['2', 'promoted'], ['7', 'waiting']] |
| TC-27 | Promoted patient sees the new status; next in line sees position 1 (AC-6) | PASS | statuses rendered |
| TC-28 | Doctor cancellation also promotes; empty list frees the slot (AC-4, AC-5) | PASS | nancy promoted=True, slot free for kenny=True |
| TC-29 | Patient can leave the waiting list; admin sees all entries (AC-6, AC-7) | PASS | status=left |
