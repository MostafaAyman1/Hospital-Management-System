"""Capture the screenshot evidence for the milestone reports.

Each scenario resets the database, then drives headless Chrome (tools/shoot.mjs)
against one deployed revision:
    http://localhost/hms-baseline  -> tag v0-baseline (original code)
    http://localhost/hms-m3        -> tag m3
    http://localhost/hms           -> current branch
Usage: python tools/evidence.py [scenario ...]     (default: all)
"""
import datetime as dt
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import regression_test as rt  # noqa: E402

HOST = __import__("os").environ.get("HMS_HOST", "http://localhost:8080")
SHOTS = ROOT / "docs" / "screenshots"
D2 = (dt.date.today() + dt.timedelta(days=2)).isoformat()
D3 = (dt.date.today() + dt.timedelta(days=3)).isoformat()


def js_set(name, value):
    return f"document.querySelector('[name=\"{name}\"]').value = {json.dumps(value)};"


def click(sel):
    return f"document.querySelector({json.dumps(sel)}).click();"


def patient_login(email, pw):
    return [{"goto": "index1.php"},
            {"eval": js_set("email", email) + js_set("password2", pw) + click('[name="patsub"]'), "waitLoad": True}]


def doctor_login(user, pw):
    return [{"goto": "index.php"},
            {"eval": js_set("username3", user) + js_set("password3", pw) + click('[name="docsub1"]'), "waitLoad": True}]


def admin_login(user="admin", pw="admin123"):
    return [{"goto": "index.php"},
            {"eval": js_set("username1", user) + js_set("password2", pw) + click('[name="adsub"]'), "waitLoad": True}]


def register(fname, lname, email, contact, pw="secret123"):
    return [{"goto": "index.php"},
            {"eval": js_set("fname", fname) + js_set("lname", lname) + js_set("email", email)
                     + js_set("contact", contact) + js_set("password", pw) + js_set("cpassword", pw)
                     + click('[name="patsub1"]'), "waitLoad": True}]


def book(doctor, date, time, spec=None):
    """Fill the booking form (tab 'Book Appointment') and submit."""
    pre = click("#list-home-list")
    fill = (f"var d=document.getElementById('doctor'); d.value={json.dumps(doctor)}; d.dispatchEvent(new Event('change'));"
            f"var a=document.querySelector('[name=\"appdate\"]'); a.value={json.dumps(date)}; a.dispatchEvent(new Event('change'));"
            f"document.getElementById('apptime').value={json.dumps(time)};")
    return [{"eval": pre, "wait": 400}, {"eval": fill, "wait": 700},
            {"eval": click('[name="app-submit"]'), "waitLoad": True}]


def run(base, out, steps, viewport=(1366, 900, False)):
    plan = {"base": f"{HOST}/{base}", "out": str(SHOTS / out), "steps": [{"viewport": list(viewport)}] + steps}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(plan, f)
    subprocess.run(["node", str(ROOT / "tools" / "shoot.mjs"), f.name], check=True)


def seed(migrations):
    rt.reset_db(migrations)


# ----------------------------------------------------------------------------- scenarios
def m1():
    seed(False)
    b = "hms-baseline"
    run(b, "m1", [{"goto": "index.php"}, {"shot": "01_home.png"}]
        + patient_login("ram@gmail.com", "ram123") + [{"shot": "02_patient_dashboard.png"},
        {"eval": click("#list-pat-list"), "wait": 600}, {"shot": "03_patient_history.png"}]
        + [{"new": True}] + doctor_login("Ganesh", "ganesh123")
        + [{"eval": click("#list-app-list"), "wait": 600}, {"shot": "04_doctor_dashboard.png"}]
        + [{"new": True}] + admin_login() + [{"eval": click("#list-doc-list"), "wait": 600},
                                             {"shot": "05_admin_dashboard.png"}])


def m2():
    seed(False)
    run("hms-baseline", "m2", patient_login("ram@gmail.com", "ram123")
        + [{"eval": click("#list-home-list"), "wait": 600}, {"shot": "mobile_before.png", "full": True}],
        viewport=(375, 812, True))
    seed(False)
    run("hms-baseline", "m2", admin_login() + [{"eval": click("#list-doc-list"), "wait": 600},
                                               {"shot": "passwords_visible.png"}])


def mr_pair(name, steps, before_seed=False, after_seed=False, shot_full=False):
    for base, label, mig in (("hms-baseline", "before", before_seed), ("hms-m3", "after", after_seed)):
        seed(mig)
        run(base, "m3", steps + [{"shot": f"{name}_{label}.png", "full": shot_full}])


def m3():
    # MR-01: book right after registering
    mr_pair("mr01", register("Nour", "Hassan", "nour@test.com", "9000000101")
            + book("Ganesh", D2, "08:00:00"), after_seed=True)
    # MR-02: cancelled slot stays blocked (Ram books+cancels, Alia books the same slot)
    steps = patient_login("ram@gmail.com", "ram123") + book("Kumar", D3, "12:00:00") + [
        {"eval": click("#list-pat-list"), "wait": 500},
        {"eval": "[...document.querySelectorAll('a[href*=\"cancel=update\"]')].pop().click();", "waitLoad": True},
        {"new": True}] + patient_login("alia@gmail.com", "alia123") + book("Kumar", D3, "12:00:00")
    mr_pair("mr02", steps, after_seed=True)
    # MR-03: namesake sees other patient's history
    mr_pair("mr03", register("Ram", "Kumar", "ram2@test.com", "9000000102")
            + [{"eval": click("#list-pat-list"), "wait": 600}], after_seed=True)
    # MR-04: admin panel without login
    mr_pair("mr04", [{"goto": "admin-panel1.php"}, {"eval": "window.scrollTo(0,0)", "wait": 300}], after_seed=True)


def m4():
    seed(True)
    run("hms", "m4", patient_login("ram@gmail.com", "ram123")
        + [{"eval": click("#list-home-list"), "wait": 600}, {"shot": "mobile_after.png", "full": True}],
        viewport=(375, 812, True))
    seed(True)
    run("hms", "m4", patient_login("william@gmail.com", "william123") + book("Kumar", D2, "10:00:00")
        + [{"new": True}] + patient_login("ram@gmail.com", "ram123")
        + [{"eval": click("#list-home-list"), "wait": 400},
           {"eval": "document.getElementById('spec').value='Pediatrician'; document.getElementById('spec').dispatchEvent(new Event('change'));", "wait": 300},
           {"eval": f"var d=document.getElementById('doctor'); d.value='Kumar'; d.dispatchEvent(new Event('change'));"
                    f"var a=document.querySelector('[name=\"appdate\"]'); a.value='{D2}'; a.dispatchEvent(new Event('change'));", "wait": 900},
           {"eval": "document.getElementById('apptime').size=6;", "wait": 200},
           {"shot": "booking_slots.png", "selector": "#list-home"}])
    seed(True)
    run("hms", "m4", admin_login() + [{"eval": click("#list-doc-list"), "wait": 600},
                                      {"shot": "passwords_hidden.png"}])


def m5():
    seed(True)
    steps = (patient_login("ram@gmail.com", "ram123") + book("Abbis", D2, "10:00:00")
             + [{"new": True}] + patient_login("alia@gmail.com", "alia123") + book("Abbis", D2, "10:00:00")
             + [{"shot": "wl_01_full_offer.png"},
                {"eval": click('[name="join-waitlist"]'), "waitLoad": True}, {"shot": "wl_02_joined.png"},
                {"eval": click('[name="join-waitlist"]') if False else "", "wait": 1}]
             + [{"new": True}] + patient_login("nancy@gmail.com", "nancy123") + book("Abbis", D2, "10:00:00")
             + [{"eval": click('[name="join-waitlist"]'), "waitLoad": True},
                {"eval": click("#list-wait-list"), "wait": 600}, {"shot": "wl_03_nancy_position2.png"}]
             + [{"new": True}] + patient_login("ram@gmail.com", "ram123")
             + [{"eval": click("#list-pat-list"), "wait": 500},
                {"eval": "[...document.querySelectorAll('a[href*=\"cancel=update\"]')].pop().click();", "waitLoad": True},
                {"shot": "wl_04_cancel_promotes.png"}]
             + [{"new": True}] + patient_login("alia@gmail.com", "alia123")
             + [{"eval": click("#list-wait-list"), "wait": 600}, {"shot": "wl_05_alia_promoted.png"},
                {"eval": click("#list-pat-list"), "wait": 600}, {"shot": "wl_06_alia_history.png"}]
             + [{"new": True}] + admin_login()
             + [{"eval": click("#list-wait-list"), "wait": 600}, {"shot": "wl_07_admin_list.png"}])
    run("hms", "m5", steps)


SCENARIOS = {"m1": m1, "m2": m2, "m3": m3, "m4": m4, "m5": m5}

if __name__ == "__main__":
    for name in (sys.argv[1:] or SCENARIOS):
        print("==", name)
        SCENARIOS[name]()
