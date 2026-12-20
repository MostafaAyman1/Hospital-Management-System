"""HTTP regression suite for the Hospital Management System.

Drives the real application over HTTP (like a browser without JavaScript) and checks
the database directly where needed.  Every run starts from a fresh copy of the seed
database (myhmsdb.sql + db/migrations/*.sql), so results are repeatable.

Usage:
    python tests/regression_test.py [--label NAME] [--no-reset]

Environment variables (defaults in brackets):
    HMS_BASE   base URL of the app            [http://localhost/hms]
    HMS_MYSQL  path to mysql client            [C:/xampp/mysql/bin/mysql.exe]
    HMS_DB     database name                   [myhmsdb]

Results are printed and written to docs/test-results/<label>.md
"""
import argparse
import datetime as dt
import http.cookiejar
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get("HMS_BASE", "http://localhost/hms").rstrip("/")
MYSQL = os.environ.get("HMS_MYSQL") or next((p for p in ("C:/xampp/mysql/bin/mysql.exe", "D:/xampp/mysql/bin/mysql.exe")
                                             if os.path.exists(p)), "mysql")
DB = os.environ.get("HMS_DB", "myhmsdb")

TOMORROW = (dt.date.today() + dt.timedelta(days=1)).isoformat()
DAY2 = (dt.date.today() + dt.timedelta(days=2)).isoformat()
DAY3 = (dt.date.today() + dt.timedelta(days=3)).isoformat()
YESTERDAY = (dt.date.today() - dt.timedelta(days=1)).isoformat()


# --------------------------------------------------------------------------- helpers
def sql(query):
    out = subprocess.run([MYSQL, "-u", "root", "-N", "-B", DB, "-e", query],
                         capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(out.stderr)
    return [line.split("\t") for line in out.stdout.strip().splitlines() if line]


def reset_db(migrations=True):
    subprocess.run([MYSQL, "-u", "root", "-e", f"DROP DATABASE IF EXISTS {DB}; CREATE DATABASE {DB};"], check=True)
    files = [ROOT / "myhmsdb.sql"]
    if migrations:
        files += sorted((ROOT / "db" / "migrations").glob("*.sql"))
    for f in files:
        with open(f, "rb") as fh:
            subprocess.run([MYSQL, "-u", "root", DB], stdin=fh, check=True)


def has_table(name):
    return bool(sql(f"SHOW TABLES LIKE '{name}'"))


class Browser:
    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.url = ""
        self.ctype = ""

    def _open(self, req):
        with self.opener.open(req, timeout=30) as r:
            self.url = r.geturl()
            self.ctype = r.headers.get("Content-Type", "")
            body = r.read()
        return body.decode("utf-8", "replace") if "pdf" not in self.ctype else body

    def get(self, path, **params):
        q = ("?" + urllib.parse.urlencode(params)) if params else ""
        return self._open(BASE + "/" + path + q)

    def post(self, path, data):
        return self._open(urllib.request.Request(BASE + "/" + path, urllib.parse.urlencode(data).encode()))

    # role helpers ------------------------------------------------------------
    def login_patient(self, email, pw):
        return self.post("func.php", {"email": email, "password2": pw, "patsub": "Login"})

    def login_doctor(self, user, pw):
        return self.post("func1.php", {"username3": user, "password3": pw, "docsub1": "Login"})

    def login_admin(self, user, pw):
        return self.post("func3.php", {"username1": user, "password2": pw, "adsub": "Login"})

    def register(self, fname, lname, email, contact, pw="secret123", gender="Male"):
        return self.post("func2.php", {"fname": fname, "lname": lname, "gender": gender, "email": email,
                                       "contact": contact, "password": pw, "cpassword": pw, "patsub1": "Register"})

    def book(self, doctor, fees, date, time):
        return self.post("admin-panel.php", {"spec": "", "doctor": doctor, "docFees": fees, "appdate": date,
                                             "apptime": time, "app-submit": "Create new entry"})


def alert(html):
    m = re.findall(r"alert\('([^']*)'\)", html)
    return m[0] if m else ""


def appt(pid, doctor, date, time):
    rows = sql(f"SELECT ID,userStatus,doctorStatus FROM appointmenttb WHERE pid='{pid}' AND doctor='{doctor}' "
               f"AND appdate='{date}' AND apptime='{time}' ORDER BY ID DESC LIMIT 1")
    return rows[0] if rows else None


def pid_of(email):
    rows = sql(f"SELECT pid FROM patreg WHERE email='{email}'")
    return rows[0][0] if rows else None


# --------------------------------------------------------------------------- tests
RESULTS = []


def case(tc, title):
    def deco(fn):
        def run():
            try:
                ok, detail = fn()
            except Exception as e:  # noqa: BLE001
                ok, detail = False, f"error: {e}"
            RESULTS.append((tc, title, "PASS" if ok else "FAIL", detail))
        run.tc = tc
        TESTS.append(run)
        return run
    return deco


TESTS = []


@case("TC-02", "Patient login with valid credentials")
def t_login_patient():
    b = Browser()
    html = b.login_patient("ram@gmail.com", "ram123")
    return ("admin-panel.php" in b.url and "Welcome" in html), f"landed on {b.url.rsplit('/', 1)[-1]}"


@case("TC-02b", "Patient login with wrong password is rejected")
def t_login_patient_bad():
    b = Browser()
    html = b.login_patient("ram@gmail.com", "wrong")
    return ("Invalid" in alert(html)), alert(html) or b.url


@case("TC-03", "Doctor login with valid credentials")
def t_login_doctor():
    b = Browser()
    html = b.login_doctor("ashok", "ashok123")
    return ("doctor-panel.php" in b.url and "Welcome" in html), f"landed on {b.url.rsplit('/', 1)[-1]}"


@case("TC-04", "Admin login with valid credentials")
def t_login_admin():
    b = Browser()
    html = b.login_admin("admin", "admin123")
    return ("admin-panel1.php" in b.url and "Doctor List" in html), f"landed on {b.url.rsplit('/', 1)[-1]}"


@case("TC-01", "New patient registration opens the dashboard")
def t_register():
    b = Browser()
    html = b.register("Test", "Patient", "tc01@test.com", "9000000001")
    return ("admin-panel.php" in b.url and "Test Patient" in html), f"landed on {b.url.rsplit('/', 1)[-1]}"


@case("TC-01b", "Registration with an already-registered email is refused (MR-07)")
def t_register_dup():
    b = Browser()
    b.register("Dup", "Ram", "ram@gmail.com", "9000000002")
    n = int(sql("SELECT COUNT(*) FROM patreg WHERE email='ram@gmail.com'")[0][0])
    return n == 1, f"{n} account(s) with ram@gmail.com"


@case("TC-05", "Booking right after registration succeeds and stores the right pid (MR-01)")
def t_book_after_register():
    b = Browser()
    b.register("New", "Comer", "tc05@test.com", "9000000005")
    html = b.book("Ganesh", 550, DAY2, "08:00:00")
    pid = pid_of("tc05@test.com")
    row = appt(pid, "Ganesh", DAY2, "08:00:00")
    return (row is not None), (alert(html) or "no alert") + f" | row for pid {pid}: {row}"


@case("TC-06", "Patient books a free future slot")
def t_book():
    b = Browser()
    b.login_patient("ram@gmail.com", "ram123")
    html = b.book("ashok", 500, TOMORROW, "10:00:00")
    row = appt(1, "ashok", TOMORROW, "10:00:00")
    return (row is not None and row[1:] == ["1", "1"]), alert(html)


@case("TC-07", "Second patient cannot double-book the same active slot")
def t_double_book():
    b = Browser()
    b.login_patient("alia@gmail.com", "alia123")
    html = b.book("ashok", 500, TOMORROW, "10:00:00")
    row = appt(2, "ashok", TOMORROW, "10:00:00")
    return row is None, alert(html)


@case("TC-08", "A cancelled slot can be booked again (MR-02)")
def t_rebook_after_cancel():
    b = Browser()
    b.login_patient("ram@gmail.com", "ram123")
    b.book("Kumar", 800, DAY3, "12:00:00")
    row = appt(1, "Kumar", DAY3, "12:00:00")
    b.get("admin-panel.php", ID=row[0], cancel="update")
    b2 = Browser()
    b2.login_patient("alia@gmail.com", "alia123")
    html = b2.book("Kumar", 800, DAY3, "12:00:00")
    row2 = appt(2, "Kumar", DAY3, "12:00:00")
    return row2 is not None, alert(html)


@case("TC-09", "Appointment history is per patient, not per name (MR-03)")
def t_history_isolation():
    b = Browser()
    b.register("Ram", "Kumar", "ram2@test.com", "9000000009")
    html = b.get("admin-panel.php")
    hist = html.split("Appointment History", 1)[-1] if "Appointment History" in html else html
    leaked = "ashok" in hist and TOMORROW in hist  # Ram (pid 1) booked ashok tomorrow in TC-06
    return not leaked, "other Ram Kumar's appointment visible" if leaked else "only own rows"


@case("TC-10", "Patient cancels own appointment")
def t_cancel_own():
    b = Browser()
    b.login_patient("ram@gmail.com", "ram123")
    row = appt(1, "ashok", TOMORROW, "10:00:00")
    html = b.get("admin-panel.php", ID=row[0], cancel="update")
    row = appt(1, "ashok", TOMORROW, "10:00:00")
    return row[1] == "0", alert(html)


@case("TC-11", "Patient cannot cancel another patient's appointment (MR-05)")
def t_cancel_idor():
    victim = sql("SELECT ID FROM appointmenttb WHERE pid=9 AND doctor='Kumar' LIMIT 1")[0][0]
    b = Browser()
    b.login_patient("ram@gmail.com", "ram123")
    b.get("admin-panel.php", ID=victim, cancel="update")
    st = sql(f"SELECT userStatus FROM appointmenttb WHERE ID={victim}")[0][0]
    return st == "1", f"victim appointment {victim} userStatus={st}"


@case("TC-11b", "Doctor cannot cancel another doctor's appointment (MR-05)")
def t_cancel_idor_doctor():
    victim = sql("SELECT ID FROM appointmenttb WHERE doctor='Tiwary' LIMIT 1")[0][0]
    b = Browser()
    b.login_doctor("ashok", "ashok123")
    b.get("doctor-panel.php", ID=victim, cancel="update")
    st = sql(f"SELECT doctorStatus FROM appointmenttb WHERE ID={victim}")[0][0]
    return st == "1", f"Tiwary's appointment {victim} doctorStatus={st}"


@case("TC-13", "Passwords are not stored in plain text (MR-09)")
def t_hash():
    Browser().register("Hash", "Check", "tc13@test.com", "9000000013", pw="plainpass1")
    pw = sql("SELECT password FROM patreg WHERE email='tc13@test.com'")[0][0]
    return pw != "plainpass1" and pw.startswith("$2y$"), f"stored value starts with {pw[:4]!r}"


@case("TC-14", "Booking a past date is rejected")
def t_past():
    b = Browser()
    b.login_patient("ram@gmail.com", "ram123")
    html = b.book("Dinesh", 700, YESTERDAY, "10:00:00")
    return appt(1, "Dinesh", YESTERDAY, "10:00:00") is None, alert(html)


@case("TC-15", "Admin panel requires admin login (MR-04)")
def t_admin_guard():
    b = Browser()
    html = b.get("admin-panel1.php")
    exposed = "Doctor List" in html and "ashok@gmail.com" in html
    return not exposed, "admin data exposed without login" if exposed else f"redirected to {b.url.rsplit('/', 1)[-1]}"


@case("TC-15b", "Doctor panel requires doctor login (MR-04)")
def t_doctor_guard():
    b = Browser()
    html = b.get("doctor-panel.php")
    exposed = "Appointments" in html and "Logout" in html and "doctor-panel.php" in b.url
    return not exposed, "doctor panel opened without login" if exposed else f"redirected to {b.url.rsplit('/', 1)[-1]}"


@case("TC-15c", "Patient cannot open the admin panel")
def t_patient_not_admin():
    b = Browser()
    b.login_patient("ram@gmail.com", "ram123")
    html = b.get("admin-panel1.php")
    return "ashok@gmail.com" not in html, f"ended on {b.url.rsplit('/', 1)[-1]}"


@case("TC-16", "Delete-doctor button honours the confirmation dialog (MR-06)")
def t_delete_confirm():
    b = Browser()
    html = b.login_admin("admin", "admin123")
    m = re.search(r'name="docsub1"[^>]*>', html)
    tag = m.group(0) if m else ""
    ok = "return confirm" in tag or "onsubmit=\"return confirm" in html
    return ok, tag[:110]


@case("TC-16b", "Admin can add and delete a doctor")
def t_add_delete_doctor():
    b = Browser()
    b.login_admin("admin", "admin123")
    b.post("admin-panel1.php", {"doctor": "Testdoc", "special": "General", "demail": "testdoc@x.com",
                                "dpassword": "testdoc123", "cdpassword": "testdoc123", "docFees": "300",
                                "docsub": "Add Doctor"})
    added = bool(sql("SELECT 1 FROM doctb WHERE email='testdoc@x.com'"))
    b.post("admin-panel1.php", {"demail": "testdoc@x.com", "docsub1": "Delete Doctor"})
    gone = not sql("SELECT 1 FROM doctb WHERE email='testdoc@x.com'")
    return added and gone, f"added={added} deleted={gone}"


@case("TC-16c", "New doctor can log in with the password set by admin")
def t_new_doctor_login():
    b = Browser()
    b.login_admin("admin", "admin123")
    b.post("admin-panel1.php", {"doctor": "Newdoc", "special": "General", "demail": "newdoc@x.com",
                                "dpassword": "newdoc123", "cdpassword": "newdoc123", "docFees": "300",
                                "docsub": "Add Doctor"})
    d = Browser()
    d.login_doctor("Newdoc", "newdoc123")
    return "doctor-panel.php" in d.url, f"landed on {d.url.rsplit('/', 1)[-1]}"


@case("TC-17", "Doctor writes a prescription that the patient can see")
def t_prescribe():
    b = Browser()
    b.login_patient("william@gmail.com", "william123")
    b.book("ashok", 500, DAY3, "16:00:00")
    row = appt(9, "ashok", DAY3, "16:00:00")
    d = Browser()
    d.login_doctor("ashok", "ashok123")
    d.post("prescribe.php", {"disease": "Flu", "allergy": "None", "prescription": "Rest TC17",
                             "fname": "William", "lname": "Blake", "appdate": DAY3, "apptime": "16:00:00",
                             "pid": "9", "ID": row[0], "prescribe": "Prescribe"})
    html = b.get("admin-panel.php")
    return "Rest TC17" in html, f"appointment {row[0]}"


@case("TC-18", "Patient downloads the bill PDF for a prescribed appointment")
def t_bill():
    b = Browser()
    b.login_patient("william@gmail.com", "william123")
    row = appt(9, "ashok", DAY3, "16:00:00")
    body = b.get("admin-panel.php", ID=row[0], generate_bill="Get Bill")
    is_pdf = "pdf" in b.ctype or (isinstance(body, bytes) and body[:4] == b"%PDF")
    return is_pdf, b.ctype


@case("TC-19", "Doctor search by patient contact returns only own patients")
def t_doctor_search():
    b = Browser()
    b.login_doctor("Kumar", "kumar123")
    html = b.post("search.php", {"contact": "8683619153", "search_submit": "Search"})
    return "William" in html, "found William" if "William" in html else "not found"


@case("TC-19b", "Logout ends the session")
def t_logout():
    b = Browser()
    b.login_patient("ram@gmail.com", "ram123")
    b.get("logout.php")
    html = b.get("admin-panel.php")
    still_in = "Welcome" in html and "Ram" in html and "admin-panel.php" in b.url
    return not still_in, f"after logout ended on {b.url.rsplit('/', 1)[-1]}"


# --------------------------------------------------------------------------- waiting list (M5)
WL = []


def wl_case(tc, title):
    def deco(fn):
        c = case(tc, title)(fn)
        TESTS.remove(c)
        WL.append(c)
        return c
    return deco


def wl_rows(doctor, date, time):
    return sql(f"SELECT pid,status FROM waitlisttb WHERE doctor='{doctor}' AND appdate='{date}' "
               f"AND apptime='{time}' ORDER BY wid")


def join(b, doctor, fees, date, time):
    return b.post("admin-panel.php", {"doctor": doctor, "docFees": fees, "appdate": date, "apptime": time,
                                      "join-waitlist": "Join waiting list"})


@wl_case("TC-20", "Full slot offers 'Join waiting list' instead of a dead end (AC-1)")
def w_offer():
    a = Browser(); a.login_patient("ram@gmail.com", "ram123"); a.book("Abbis", 1500, DAY2, "10:00:00")
    b = Browser(); b.login_patient("alia@gmail.com", "alia123")
    html = b.book("Abbis", 1500, DAY2, "10:00:00")
    return "join-waitlist" in html, alert(html) or "offer shown"


@wl_case("TC-21", "Patient joins the waiting list of a full slot")
def w_join():
    b = Browser(); b.login_patient("alia@gmail.com", "alia123")
    html = join(b, "Abbis", 1500, DAY2, "10:00:00")
    return wl_rows("Abbis", DAY2, "10:00:00") == [["2", "waiting"]], alert(html)


@wl_case("TC-22", "Duplicate waiting-list request is refused (AC-2)")
def w_dup():
    b = Browser(); b.login_patient("alia@gmail.com", "alia123")
    html = join(b, "Abbis", 1500, DAY2, "10:00:00")
    return len(wl_rows("Abbis", DAY2, "10:00:00")) == 1, alert(html)


@wl_case("TC-23", "Slot holder cannot join their own slot's waiting list (AC-2)")
def w_holder():
    b = Browser(); b.login_patient("ram@gmail.com", "ram123")
    html = join(b, "Abbis", 1500, DAY2, "10:00:00")
    return all(r[0] != "1" for r in wl_rows("Abbis", DAY2, "10:00:00")), alert(html)


@wl_case("TC-24", "Joining a free slot is refused — book it instead (AC-3)")
def w_free():
    b = Browser(); b.login_patient("alia@gmail.com", "alia123")
    html = join(b, "Abbis", 1500, DAY2, "14:00:00")
    return not wl_rows("Abbis", DAY2, "14:00:00"), alert(html)


@wl_case("TC-25", "Invalid action: not logged in / past date / unknown doctor is refused (AC-3)")
def w_invalid():
    anon = Browser(); join(anon, "Abbis", 1500, DAY2, "10:00:00")
    b = Browser(); b.login_patient("nancy@gmail.com", "nancy123")
    join(b, "Abbis", 1500, YESTERDAY, "10:00:00")
    join(b, "Nobody", 100, DAY2, "10:00:00")
    join(b, "Abbis", 1500, DAY2, "09:30:00")
    n = int(sql("SELECT COUNT(*) FROM waitlisttb WHERE pid=7 OR doctor='Nobody' OR appdate<CURDATE()")[0][0])
    return n == 0, f"{n} invalid entries stored"


@wl_case("TC-26", "Cancellation promotes the first waiting patient (FIFO) (AC-4)")
def w_promote():
    c = Browser(); c.login_patient("nancy@gmail.com", "nancy123"); join(c, "Abbis", 1500, DAY2, "10:00:00")
    a = Browser(); a.login_patient("ram@gmail.com", "ram123")
    row = appt(1, "Abbis", DAY2, "10:00:00")
    a.get("admin-panel.php", ID=row[0], cancel="update")
    alia = appt(2, "Abbis", DAY2, "10:00:00")
    rows = wl_rows("Abbis", DAY2, "10:00:00")
    ok = alia is not None and alia[1:] == ["1", "1"] and rows == [["2", "promoted"], ["7", "waiting"]]
    return ok, f"alia appt={alia} list={rows}"


@wl_case("TC-27", "Promoted patient sees the new status; next in line sees position 1 (AC-6)")
def w_status():
    b = Browser(); b.login_patient("alia@gmail.com", "alia123")
    html = b.get("admin-panel.php")
    c = Browser(); c.login_patient("nancy@gmail.com", "nancy123")
    html2 = c.get("admin-panel.php")
    return "Promoted" in html and re.search(r"Waiting[^<]*#1", html2) is not None, "statuses rendered"


@wl_case("TC-28", "Doctor cancellation also promotes; empty list frees the slot (AC-4, AC-5)")
def w_doctor_cancel():
    d = Browser(); d.login_doctor("Abbis", "abbis123")
    row = appt(2, "Abbis", DAY2, "10:00:00")
    d.get("doctor-panel.php", ID=row[0], cancel="update")
    nancy = appt(7, "Abbis", DAY2, "10:00:00")
    row2 = appt(7, "Abbis", DAY2, "10:00:00")
    d.get("doctor-panel.php", ID=row2[0], cancel="update")
    e = Browser(); e.login_patient("kenny@gmail.com", "kenny123")
    e.book("Abbis", 1500, DAY2, "10:00:00")
    kenny = appt(8, "Abbis", DAY2, "10:00:00")
    return nancy is not None and kenny is not None, f"nancy promoted={nancy is not None}, slot free for kenny={kenny is not None}"


@wl_case("TC-29", "Patient can leave the waiting list; admin sees all entries (AC-6, AC-7)")
def w_leave_admin():
    b = Browser(); b.login_patient("peter@gmail.com", "peter123")
    join(b, "Abbis", 1500, DAY2, "10:00:00")
    wid = sql("SELECT wid FROM waitlisttb WHERE pid=10 AND status='waiting'")[0][0]
    b.get("admin-panel.php", leave_wait=wid)
    st = sql(f"SELECT status FROM waitlisttb WHERE wid={wid}")[0][0]
    a = Browser(); html = a.login_admin("admin", "admin123")
    return st == "left" and "Waiting List" in html and "Peter" in html, f"status={st}"


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="run")
    ap.add_argument("--no-reset", action="store_true")
    ap.add_argument("--no-migrations", action="store_true", help="baseline run: seed data only")
    args = ap.parse_args()
    if not args.no_reset:
        reset_db(not args.no_migrations)
    tests = TESTS + (WL if has_table("waitlisttb") else [])
    for t in tests:
        t()
    passed = sum(1 for r in RESULTS if r[2] == "PASS")
    width = max(len(r[1]) for r in RESULTS)
    for tc, title, st, detail in RESULTS:
        print(f"{tc:7} {st:4}  {title:{width}}  {detail}")
    print(f"\n{passed}/{len(RESULTS)} passed   (base={BASE}, run {dt.datetime.now():%Y-%m-%d %H:%M})")

    out = ROOT / "docs" / "test-results" / f"{args.label}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# Regression run: {args.label}", "",
             f"Date: {dt.datetime.now():%Y-%m-%d %H:%M} · Base URL: {BASE} · "
             f"Git revision: {subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()}",
             "", f"**Result: {passed}/{len(RESULTS)} passed**", "",
             "| TC | Test | Result | Actual / detail |", "|---|---|---|---|"]
    lines += [f"| {tc} | {title} | {st} | {detail.replace('|', '/')} |" for tc, title, st, detail in RESULTS]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("report:", out)
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
