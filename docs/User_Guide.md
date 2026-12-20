# User Guide — Global Hospitals HMS (v1.0)

## Patients

1. **Register** on the home page (`index.php`): first name, last name, email, phone, password (at least 6 characters) and gender. Each email can be registered only once.
2. **Log in** at *Patient Login* (`index1.php`) with your email and password.
3. **Book an appointment** (*Book Appointment* tab):
   1. Choose a specialization. The doctor list then shows only matching doctors.
   2. Choose a doctor. The consultancy fee is filled in automatically.
   3. Choose a date (today or later).
   4. Choose a time. Times that are already booked are marked **(booked)**.
   5. Press **Create new entry**.
4. **Fully booked time:** the page shows a yellow notice with **Join waiting list**. Join it, and if the patient holding that slot (or the doctor) cancels, the appointment is booked for you automatically. The first patient to join gets the slot first.
5. **My Waiting List** tab shows each entry's status:
   - *Waiting (position #n)*
   - *Promoted - appointment booked*
   - *Left the list*
   - *Expired*: the time passed before a seat became free

   While an entry is *Waiting*, you can **Leave** it.
6. **Appointment History** lists your appointments with their status (Active / Cancelled by You / Cancelled by Doctor). Press **Cancel** to withdraw from an active appointment.
7. **Prescriptions** lists your prescriptions. **Get Bill** downloads the bill as a PDF.

## Doctors

1. Log in on the home page, *Doctor* tab, with the username and password the administrator created.
2. **Appointments** lists your appointments. **Cancel** cancels an appointment. If patients are waiting for that slot, the first one is booked automatically. **Prescribe** opens the prescription form for an active appointment.
3. **Prescription List** shows what you have prescribed. The search box at the top finds your appointments by the patient's phone number.

## Administrator (receptionist)

1. Log in on the home page, *Admin* tab.
2. Use the tabs:
   - **Doctor List**, **Patient List**, **Appointment Details**, **Prescription List**, **Queries**, each with a search box.
   - **Waiting List** shows all waiting-list entries and their status.
3. **Add Doctor:** name, specialization, email, password (stored encrypted) and fee.
4. **Delete Doctor:** enter the doctor's email and confirm. Pressing *Cancel* in the dialog keeps the doctor.

Passwords are never displayed. If a user forgets their password, the administrator re-creates the account.
