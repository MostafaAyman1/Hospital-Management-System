"""Generate architecture / ERD / module diagrams for the HMS maintenance docs.

Usage: python diagrams.py <output_dir> [stage]
stage = baseline (default) | final
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(sys.argv[1])
STAGE = sys.argv[2] if len(sys.argv) > 2 else "baseline"
OUT.mkdir(parents=True, exist_ok=True)

BLUE, GREEN, ORANGE, GREY, RED = "#dbe8f7", "#dcefdc", "#fbe5cc", "#eeeeee", "#f8d7d7"


def box(ax, x, y, w, h, text, color=BLUE, size=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec="#33475b", lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size,
            fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2, label="", both=False):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="<->" if both else "->", color="#33475b", lw=1.2))
    if label:
        ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2, label, fontsize=7.5, color="#33475b")


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(OUT / name, dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- architecture
def architecture():
    fig, ax = canvas(12, 8.2)
    ax.text(6, 7.9, "HMS architecture (" + ("baseline v0" if STAGE == "baseline" else "after maintenance v1.0") + ")",
            ha="center", fontsize=13, fontweight="bold")
    box(ax, 0.3, 6.6, 11.4, 0.8, "Browser  (HTML5 / Bootstrap / jQuery / SweetAlert)  —  Patient · Doctor · Admin",
        GREY, 10, True)

    box(ax, 0.3, 4.9, 3.6, 1.2, "Public pages\nindex.php (register + doctor/admin login)\nindex1.php (patient login)\ncontact.html / services.html")
    box(ax, 4.2, 4.9, 3.6, 1.2, "Role dashboards\nadmin-panel.php  = PATIENT panel\ndoctor-panel.php = DOCTOR panel\nadmin-panel1.php = ADMIN panel")
    box(ax, 8.1, 4.9, 3.6, 1.2, "Feature pages\nprescribe.php · search.php\nappsearch / patientsearch /\ndoctorsearch / messearch.php")

    if STAGE == "baseline":
        box(ax, 0.3, 2.9, 11.4, 1.4,
            "Request handlers (mixed with HTML)\nfunc.php (patient login) · func1.php (doctor login) · func2.php (patient registration) · "
            "func3.php (admin login)\nnewfunc.php (doctor/spec dropdowns) · contact.php · logout.php / logout1.php\n"
            "Every file opens its own mysqli_connect('localhost','root','','myhmsdb') and builds SQL by string concatenation",
            ORANGE, 9)
    else:
        box(ax, 0.3, 3.65, 5.5, 0.8, "include/session.php  —  role guards (require_patient / doctor / admin)", GREEN, 9)
        box(ax, 6.2, 3.65, 5.5, 0.8, "include/appointments.php — slot check · book · cancel · waiting list", GREEN, 9)
        box(ax, 0.3, 2.75, 5.5, 0.7, "include/db.php — single connection + prepared-statement helper", GREEN, 9)
        box(ax, 6.2, 2.75, 5.5, 0.7, "func*.php — thin login / registration handlers (password_hash)", GREEN, 9)

    box(ax, 0.3, 1.2, 7.6, 1.1, "MySQL database  myhmsdb\npatreg · doctb · admintb · appointmenttb · prestb · contact"
        + (" · waitlisttb" if STAGE != "baseline" else ""), BLUE, 10, True)
    box(ax, 8.2, 1.2, 3.5, 1.1, "TCPDF library\n(bill PDF generation)", GREY, 9)

    arrow(ax, 6, 6.6, 6, 6.1, "HTTP GET/POST", both=True)
    arrow(ax, 2.1, 4.9, 2.1, 4.45 if STAGE != "baseline" else 4.3)
    arrow(ax, 6.0, 4.9, 6.0, 4.45 if STAGE != "baseline" else 4.3)
    arrow(ax, 9.9, 4.9, 9.9, 4.45 if STAGE != "baseline" else 4.3)
    arrow(ax, 4.0, 2.75 if STAGE != "baseline" else 2.9, 4.0, 2.3, "mysqli", both=True)
    arrow(ax, 9.9, 2.75 if STAGE != "baseline" else 2.9, 9.9, 2.3)
    save(fig, f"architecture_{STAGE}.png")


# ---------------------------------------------------------------- ERD
def table(ax, x, y, name, cols, color=BLUE):
    h = 0.32 * (len(cols) + 1)
    box(ax, x, y - h, 2.6, h, "", color)
    ax.text(x + 1.3, y - 0.18, name, ha="center", va="center", fontsize=9.5, fontweight="bold")
    ax.plot([x, x + 2.6], [y - 0.34, y - 0.34], color="#33475b", lw=0.8)
    for i, c in enumerate(cols):
        ax.text(x + 0.1, y - 0.55 - i * 0.3, c, fontsize=7.8, va="center")
    return h


def erd():
    fig, ax = canvas(12, 7.6)
    ax.text(6, 7.35, "Database entities — myhmsdb" + (" (with waiting list)" if STAGE != "baseline" else " (baseline)"),
            ha="center", fontsize=13, fontweight="bold")
    table(ax, 0.2, 6.9, "patreg", ["PK pid INT AI", "fname, lname", "gender", "email", "contact", "password",
                                   "cpassword"])
    table(ax, 4.6, 6.9, "appointmenttb", ["PK ID INT AI", "pid  (→ patreg)", "fname, lname, gender", "email, contact",
                                          "doctor (→ doctb.username)", "docFees", "appdate, apptime",
                                          "userStatus 1/0", "doctorStatus 1/0"])
    table(ax, 9.2, 6.9, "doctb", ["username (no PK)", "password", "email", "spec", "docFees"])
    table(ax, 4.6, 3.3, "prestb", ["doctor", "pid (→ patreg)", "ID (→ appointmenttb)", "fname, lname",
                                   "appdate, apptime", "disease, allergy", "prescription"])
    table(ax, 0.2, 3.3, "admintb", ["username", "password"], GREY)
    table(ax, 0.2, 2.0, "contact", ["name, email", "contact, message"], GREY)
    if STAGE != "baseline":
        table(ax, 9.2, 3.3, "waitlisttb (NEW)", ["PK wid INT AI", "pid (→ patreg)", "doctor, appdate, apptime",
                                                 "status waiting/promoted/", "         left/expired",
                                                 "created_at", "promoted_appointment_id", "UNIQUE active entry"], GREEN)
        arrow(ax, 9.2, 2.4, 2.8, 4.6)
        arrow(ax, 10.5, 3.3, 10.5, 5.3)
    arrow(ax, 2.8, 5.9, 4.6, 5.9, "1 .. *")
    arrow(ax, 9.2, 5.9, 7.2, 5.9, "1..* (name)")
    arrow(ax, 5.9, 3.95, 5.9, 3.3, "1 .. 0..1")
    ax.text(0.2, 0.25, "Note: no FOREIGN KEY constraints exist in the baseline schema — relations are implicit "
            "(by pid / ID / doctor username).", fontsize=8, style="italic")
    save(fig, f"erd_{STAGE}.png")


# ---------------------------------------------------------------- data flow: booking
def booking_flow():
    fig, ax = canvas(12, 4.2)
    ax.text(6, 4.0, "Data flow — patient books / cancels an appointment" +
            (" (with waiting list)" if STAGE != "baseline" else ""), ha="center", fontsize=12, fontweight="bold")
    box(ax, 0.2, 2.2, 2.0, 1.0, "Patient\n(browser)", GREY, 9, True)
    box(ax, 2.9, 2.2, 2.5, 1.0, "admin-panel.php\napp-submit / cancel", BLUE, 9)
    box(ax, 6.1, 2.2, 2.4, 1.0, "slot free?\n(doctor+date+time)", ORANGE, 9)
    box(ax, 9.2, 2.9, 2.6, 0.8, "INSERT appointmenttb", GREEN, 9)
    if STAGE == "baseline":
        box(ax, 9.2, 1.7, 2.6, 0.8, "alert: doctor not available", RED, 9)
    else:
        box(ax, 9.2, 1.7, 2.6, 0.8, "offer: Join waiting list\nINSERT waitlisttb", GREEN, 9)
        box(ax, 2.9, 0.3, 8.9, 0.8, "cancel → userStatus/doctorStatus = 0 → promote first 'waiting' entry FIFO → "
            "INSERT appointmenttb + status 'promoted'", GREEN, 8.5)
    arrow(ax, 2.2, 2.7, 2.9, 2.7)
    arrow(ax, 5.4, 2.7, 6.1, 2.7)
    arrow(ax, 8.5, 2.9, 9.2, 3.2, "yes")
    arrow(ax, 8.5, 2.5, 9.2, 2.1, "no")
    save(fig, f"booking_flow_{STAGE}.png")


architecture()
erd()
booking_flow()
print("diagrams written to", OUT)
