# Regression run: m3-baseline

Date: 2026-12-20 22:40 · Base URL: http://localhost:8080/hms-baseline · Git revision: f21d71e

**Result: 14/26 passed**

| TC | Test | Result | Actual / detail |
|---|---|---|---|
| TC-02 | Patient login with valid credentials | PASS | landed on admin-panel.php |
| TC-02b | Patient login with wrong password is rejected | PASS | Invalid Username or Password. Try Again! |
| TC-03 | Doctor login with valid credentials | PASS | landed on doctor-panel.php |
| TC-04 | Admin login with valid credentials | PASS | landed on admin-panel1.php |
| TC-01 | New patient registration opens the dashboard | PASS | landed on admin-panel.php |
| TC-01b | Registration with an already-registered email is refused (MR-07) | FAIL | 2 account(s) with ram@gmail.com |
| TC-05 | Booking right after registration succeeds and stores the right pid (MR-01) | FAIL | no alert / row for pid 14: None |
| TC-06 | Patient books a free future slot | PASS | Your appointment successfully booked |
| TC-07 | Second patient cannot double-book the same active slot | PASS | We are sorry to inform that the doctor is not available in this time or date. Please choose different time or date! |
| TC-08 | A cancelled slot can be booked again (MR-02) | FAIL | We are sorry to inform that the doctor is not available in this time or date. Please choose different time or date! |
| TC-09 | Appointment history is per patient, not per name (MR-03) | FAIL | other Ram Kumar's appointment visible |
| TC-10 | Patient cancels own appointment | PASS | Your appointment successfully cancelled |
| TC-11 | Patient cannot cancel another patient's appointment (MR-05) | FAIL | victim appointment 12 userStatus=0 |
| TC-11b | Doctor cannot cancel another doctor's appointment (MR-05) | FAIL | Tiwary's appointment 13 doctorStatus=0 |
| TC-13 | Passwords are not stored in plain text (MR-09) | FAIL | stored value starts with 'plai' |
| TC-14 | Booking a past date is rejected | PASS | Select a time or date in the future! |
| TC-15 | Admin panel requires admin login (MR-04) | FAIL | admin data exposed without login |
| TC-15b | Doctor panel requires doctor login (MR-04) | FAIL | doctor panel opened without login |
| TC-15c | Patient cannot open the admin panel | FAIL | ended on admin-panel1.php |
| TC-16 | Delete-doctor button honours the confirmation dialog (MR-06) | FAIL | name="docsub1" value="Delete Doctor" class="btn btn-primary" onclick="confirm('do you really want to delete?') |
| TC-16b | Admin can add and delete a doctor | PASS | added=True deleted=True |
| TC-16c | New doctor can log in with the password set by admin | PASS | landed on doctor-panel.php |
| TC-17 | Doctor writes a prescription that the patient can see | PASS | appointment 16 |
| TC-18 | Patient downloads the bill PDF for a prescribed appointment | FAIL | text/html; charset=UTF-8 |
| TC-19 | Doctor search by patient contact returns only own patients | PASS | found William |
| TC-19b | Logout ends the session | PASS | after logout ended on admin-panel.php |
