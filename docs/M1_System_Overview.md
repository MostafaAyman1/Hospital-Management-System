# Milestone 1 — System Baseline and Understanding

**Course:** Software Maintenance · **Project:** Legacy Software Maintenance & Modernization
**System:** Hospital Management System (HMS) — "Global Hospitals"
**Team:** Mostafa Ayman (ID 372, SE3) · Ziad Hytham (ID 308, SE3)
**Baseline revision:** tag `v0-baseline` = upstream commit `777fda4`

## 1. Chosen system

| Item | Value |
|---|---|
| Name | Hospital Management System (Global Hospitals) |
| Source | https://github.com/kishan0725/Hospital-Management-System (author: Kishan Lal) |
| Upstream history | 26 commits, 2019 – 2024, last functional change 2020 |
| License | **No LICENSE file in the repository.** We use it only for academic maintenance practice, with attribution, and do not redistribute it commercially. |
| Size | ~3,400 lines of application PHP in 25 files, plus bundled libraries (TCPDF, CKEditor, Bootstrap themes) |
| Technology stack | PHP 5/7-style procedural code + `mysqli`, MySQL/MariaDB, HTML5, Bootstrap 4.0.0-beta (CDN), jQuery 3.2.1 slim, SweetAlert2, TCPDF (bill PDF) |
| Runtime used by us | XAMPP 8.2.12 (Apache 2.4, PHP 8.2, MariaDB 10.4) on Windows 11 |

### Mapping of the course scenario to this system

The project guide describes a course-registration system. We apply each required workflow to its equivalent in HMS:

| Guide term | HMS equivalent |
|---|---|
| Student | Patient (`patreg`) |
| Course | Doctor + date + time slot (one patient per slot) |
| Course is full | The doctor's slot already has an active appointment |
| Registration | Book an appointment |
| Withdrawal | Cancel an appointment (by patient or by doctor) |
| Course search | Find a doctor / specialization / available slot |
| Administrator workflows | Admin panel: add / delete doctor, view patients, appointments, prescriptions, messages |
| Waiting list (new feature) | Patient joins a queue for a booked slot; when it is cancelled the first waiting patient is booked automatically |

## 2. Key users

| User | Entry point | What they do |
|---|---|---|
| Patient | `index.php` (register) / `index1.php` (login) | Register, book appointment, view history, cancel, view prescriptions, download bill (PDF) |
| Doctor | `index.php` → Doctor tab | View own appointments, cancel, write prescriptions, search patient by contact |
| Administrator (receptionist) | `index.php` → Admin tab | Add / delete doctors; list and search doctors, patients, appointments, prescriptions and contact messages |

## 3. Setup instructions (reproducible)

1. Install **XAMPP 8.2** (`winget install ApacheFriends.Xampp.8.2`) and start **Apache** and **MySQL** from the XAMPP Control Panel.
2. Clone the repository. On Windows the bundled `vendor/ckeditor` and `TCPDF` paths are longer than 260 characters, so enable long paths first:
   `git -c core.longpaths=true clone <repo-url> C:\xampp\htdocs\hms`
3. Open `http://localhost/phpmyadmin`, create a database named **`myhmsdb`**, and import `myhmsdb.sql` (or run `mysql -u root -e "CREATE DATABASE myhmsdb"` and `mysql -u root myhmsdb < myhmsdb.sql`).
4. Browse to `http://localhost/hms/`.
5. Test accounts from the seed data: admin `admin / admin123`; doctor `ashok / ashok123`; patient `ram@gmail.com / ram123`.

**Setup issues we recorded:**

- **S-1:** Plain `git clone` on Windows fails with *"Filename too long"* and leaves the working tree incomplete. Workaround: `core.longpaths=true`.
- **S-2:** `include/config.php` points to a database named `hms`, which does not exist. The file is not used by any page, so this is dead configuration.
- **S-3:** The DB credentials (`root` with an empty password) are hard-coded in 15+ files, so changing the database password requires editing all of them.

## 4. Baseline evidence (unmodified system running)

![Fig 1 — Home page with Patient / Doctor / Admin tabs](screenshots/m1/01_home.png)
![Fig 2 — Patient dashboard after login (book appointment)](screenshots/m1/02_patient_dashboard.png)
![Fig 3 — Patient appointment history](screenshots/m1/03_patient_history.png)
![Fig 4 — Doctor dashboard: appointments](screenshots/m1/04_doctor_dashboard.png)
![Fig 5 — Admin dashboard: doctor list](screenshots/m1/05_admin_dashboard.png)

## 5. Feature inventory

| # | Module | Feature | Files |
|---|---|---|---|
| F1 | Public | Home page with three role tabs, About, Contact form | `index.php`, `services.html`, `contact.html`, `contact.php` |
| F2 | Patient | Self-registration (name, email, phone, gender, password ≥ 6 chars) | `index.php`, `func2.php` |
| F3 | Patient | Login by email + password | `index1.php`, `func.php` |
| F4 | Patient | Book appointment: specialization → doctor → fee auto-filled → date → fixed time slot (8, 10, 12, 14, 16 h) | `admin-panel.php`, `newfunc.php` |
| F5 | Patient | Appointment history with status (Active / cancelled by you / cancelled by doctor) | `admin-panel.php` |
| F6 | Patient | Cancel own appointment | `admin-panel.php?cancel` |
| F7 | Patient | View prescriptions; generate bill as PDF | `admin-panel.php`, TCPDF |
| F8 | Doctor | Login; list own appointments; cancel; prescribe | `func1.php`, `doctor-panel.php`, `prescribe.php` |
| F9 | Doctor | Search appointments by patient contact | `search.php` |
| F10 | Admin | Login; list doctors / patients / appointments / prescriptions / messages | `func3.php`, `admin-panel1.php` |
| F11 | Admin | Add doctor (name, specialization, email, password, fee); delete doctor by email | `admin-panel1.php` |
| F12 | Admin | Search doctor by email, patient / appointment / message by contact | `doctorsearch.php`, `patientsearch.php`, `appsearch.php`, `messearch.php` |
| F13 | All | Logout | `logout.php`, `logout1.php` |

## 6. Architecture and data flow

![Fig 6 — Module / layer architecture of the baseline](diagrams/architecture_baseline.png)

![Fig 7 — Booking data flow in the baseline](diagrams/booking_flow_baseline.png)

The system is a **page-centric procedural PHP application**. There is no MVC separation: every page mixes HTML, SQL and business rules. Sessions (`$_SESSION`) carry the logged-in identity: `pid`, name and contact for a patient, `dname` for a doctor, `username` for an admin.

## 7. Major code modules

| Module | Responsibility | Notes / smells seen during comprehension |
|---|---|---|
| `func.php` | Patient login handler + an unused `display_admin_panel()` HTML dump | duplicated in `func2/func3` |
| `func1.php` | Doctor login | — |
| `func2.php` | Patient registration | does not set `pid` in the session |
| `func3.php` | Admin login | — |
| `newfunc.php` | `display_docs()`, `display_specs()` dropdown helpers | contains dead `update_data` handler (column `payment` does not exist) |
| `admin-panel.php` | **Patient** dashboard: booking, cancel, history, prescriptions, bill | name is misleading; 617 lines |
| `doctor-panel.php` | Doctor dashboard | no session guard |
| `admin-panel1.php` | Admin dashboard | **no session guard at all** |
| `prescribe.php` | Doctor writes prescription | — |
| `*search.php` | Search pages | SQL built from raw POST input |
| `include/*` | Template leftovers (`config.php`, `checklogin.php`, …) | not used by the application |

Files that are referenced in forms or links but **do not exist**: `appointment.php`, `updated.php`, `adddoc.php`, `patientdetails.php`.

## 8. Database entities

![Fig 8 — Entities and implicit relations](diagrams/erd_baseline.png)

| Table | Purpose | Key |
|---|---|---|
| `patreg` | Patients (also stores `cpassword`, the confirmation password) | `pid` AUTO_INCREMENT |
| `doctb` | Doctors, specialization, fee | **no primary key**; doctor is referenced by `username` |
| `admintb` | Admin account | none |
| `appointmenttb` | Appointments with `userStatus` / `doctorStatus` flags (1 = active, 0 = cancelled) | `ID` AUTO_INCREMENT |
| `prestb` | Prescriptions linked to an appointment `ID` | none |
| `contact` | Messages from the contact form | none |

## 9. Dependencies

- **Server:** PHP ≥ 7 with the `mysqli` extension, MySQL/MariaDB, Apache.
- **Bundled:** TCPDF (PDF bill), CKEditor and theme assets (unused by the core flows).
- **CDN at runtime:** Bootstrap 4.0.0-beta, jQuery 3.2.1 slim, Popper 1.11, SweetAlert2 7.33, Font Awesome 4.7, Google Fonts. The pages need internet access to render correctly.

## 10. Team roles and contribution plan

| Member | Role | Main ownership (Milestones 2–6) |
|---|---|---|
| **Mostafa Ayman** (372) | Maintenance lead / back-end | Patient module (registration, booking, cancel); security fixes (access control, SQL injection, password hashing); **waiting-list feature**; refactoring into `include/db.php` / `include/appointments.php` |
| **Ziad Hytham** (308) | QA lead / front-end and docs | Doctor and Admin modules; responsive UI and Bootstrap upgrade (adaptive); doctor search by specialization (perfective); test cases, regression suite, maintenance log; final report and slides |

**Working agreement:**

- One shared Git repository.
- Every commit message starts with the maintenance-request ID (for example `MR-02: …`).
- Each member commits their own work from their own Git identity.
- Milestone deliveries are tagged `m1` … `m6`, and the final release is `v1.0`.
- Every change is tested against the regression checklist before it is merged.
