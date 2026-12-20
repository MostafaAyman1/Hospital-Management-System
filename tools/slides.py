"""Build the Milestone 6 presentation (python-pptx). Usage: python tools/slides.py out.pptx"""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

D = Path(__file__).resolve().parent.parent / "docs"
NAVY, GREY = RGBColor(0x1F, 0x3A, 0x5F), RGBColor(0x55, 0x55, 0x55)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide(title, bullets=(), image=None, image2=None, note=""):
    s = prs.slides.add_slide(BLANK)
    tb = s.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.9)).text_frame
    tb.text = title
    tb.paragraphs[0].runs[0].font.size = Pt(30)
    tb.paragraphs[0].runs[0].font.bold = True
    tb.paragraphs[0].runs[0].font.color.rgb = NAVY
    left_w = 5.6 if (image or image2) else 12.3
    if bullets:
        body = s.shapes.add_textbox(Inches(0.5), Inches(1.4), Inches(left_w), Inches(5.6)).text_frame
        body.word_wrap = True
        for i, b in enumerate(bullets):
            p = body.paragraphs[0] if i == 0 else body.add_paragraph()
            p.text = ("• " if not b.startswith("  ") else "    – ") + b.strip()
            p.font.size = Pt(18 if not b.startswith("  ") else 15)
            p.font.color.rgb = GREY if b.startswith("  ") else RGBColor(0x22, 0x22, 0x22)
            p.space_after = Pt(8)
    x = Inches(6.4) if bullets else Inches(0.5)
    w = Inches(6.5) if bullets else Inches(12.3)
    if image and image2 and bullets:   # stacked on the right, each 4.4in wide (~2.9in high)
        s.shapes.add_picture(str(D / image), Inches(7.6), Inches(1.4), width=Inches(4.4))
        s.shapes.add_picture(str(D / image2), Inches(7.6), Inches(4.45), width=Inches(4.4))
    elif image and image2:             # side by side, height-capped
        for img, left in ((image, Inches(0.5)), (image2, Inches(6.9))):
            pic = s.shapes.add_picture(str(D / img), left, Inches(1.4), width=Inches(6.0))
            if pic.height > Inches(5.8):
                ratio = Inches(5.8) / pic.height
                pic.height, pic.width = Inches(5.8), int(pic.width * ratio)
    elif image:
        pic = s.shapes.add_picture(str(D / image), x, Inches(1.4), width=w)
        if pic.height > Inches(5.8):
            ratio = Inches(5.8) / pic.height
            pic.height, pic.width = Inches(5.8), int(pic.width * ratio)
    if note:
        s.notes_slide.notes_text_frame.text = note
    return s


slide("Maintaining a Legacy Hospital Management System",
      ["Software Maintenance project — six milestones, 12 weeks",
       "Mostafa Ayman (372) · Ziad Hytham (308) — SE3",
       "System: kishan0725/Hospital-Management-System (PHP + MySQL)",
       "Baseline tag v0-baseline  →  release tag v1.0"],
      "screenshots/m1/01_home.png")
slide("The inherited system (M1)",
      ["3 roles: patient, doctor, admin", "~3,400 lines procedural PHP, 6 tables, no foreign keys",
       "Course scenario mapped: student→patient, course→doctor slot,", "  registration→booking, withdrawal→cancellation",
       "Setup issues: long Windows paths, hard-coded DB in 24 places"],
      "diagrams/architecture_baseline.png")
slide("Assessment (M2): 14 maintenance requests",
      ["Corrective: MR-01…07 (lost pid, blocked slots, history by name,", "  no login on admin panel, IDOR cancel, ignored confirm, duplicate email)",
       "Adaptive: MR-10 responsive, MR-11 Bootstrap/PHP 8", "Perfective: MR-09 password hashing, MR-12 booking UX, MR-14 waiting list",
       "Preventive: MR-08 SQL injection, MR-13 duplicated code",
       "Impact matrix + acceptance criteria + regression suite written first"])
slide("Corrective (M3): admin panel without login",
      ["Before: /admin-panel1.php opened for anyone", "Root cause: no session check; admin and patient shared one session key",
       "Fix: include/session.php role guards + admin flag", "One commit per defect: MR-01 … MR-07"],
      "screenshots/m3/mr04_before.png")
slide("Corrective (M3): register then book",
      ["Before: fatal SQL error — pid never stored after registration", "Root cause: $row['pid'] read from an undefined variable",
       "Fix: mysqli_insert_id() → session", "Verified by TC-05"],
      "screenshots/m3/mr01_before.png", "screenshots/m3/mr01_after.png")
slide("Adaptive & perfective (M4)",
      ["Responsive dashboards (was a fixed 950px content area)", "One supported stack: Bootstrap 4.6.2 + jQuery 3.7.1",
       "bcrypt passwords, upgraded on next login; never displayed", "Booking form marks booked times before submitting"],
      "screenshots/m4/booking_slots.png")
slide("Mobile before / after (MR-10)", [], "screenshots/m2/mobile_before.png", "screenshots/m4/mobile_after.png")
slide("Waiting list (M5): behaviour",
      ["Full slot → 'Join waiting list' offered", "Duplicate / holder / free slot / past / anonymous → refused",
       "Any cancellation promotes the earliest waiting patient (FIFO)", "  in one DB transaction; unique keys stop double booking",
       "Statuses: Waiting #n · Promoted · Left · Expired; admin overview"],
      "diagrams/booking_flow_final.png")
slide("Waiting list demo", [], "screenshots/m5/wl_01_full_offer.png", "screenshots/m5/wl_04_cancel_promotes.png")
slide("Preventive refactoring (M5)",
      ["mysqli_connect call sites: 24 → 1 (include/db.php)", "func*.php: 831 → 167 lines (dead copies removed)",
       "Cancel logic: 2 copies → 1 (include/appointments.php)", "Prepared statements for all request-driven queries"],
      "diagrams/architecture_final.png")
slide("Regression testing (M6)",
      ["36 automated HTTP test cases, fresh DB per run", "v0-baseline: 14/26 · m3: 27/36 · v1.0: 36/36",
       "Found MR-15: bill PDF broken on PHP 8 (old TCPDF) → fixed",
       "Known limits: upgrade TCPDF; no notification on promotion"])
slide("Lessons learned",
      ["Write the regression suite before changing code", "One MR per commit = traceable evidence and easy rollback",
       "Close security holes before adding features", "Centralise rules before extending them (refactor → feature)",
       "Environment work on legacy systems is real maintenance work"])
slide("Live demo", ["1. Original vs maintained: /hms-baseline vs /hms", "2. Admin panel without login (before / after)",
                    "3. Booking → full slot → join waiting list → cancel → promoted", "4. Run tests/regression_test.py",
                    "Questions?"])

out = sys.argv[1] if len(sys.argv) > 1 else "HMS_Presentation.pptx"
prs.save(out)
print("wrote", out, len(prs.slides), "slides")
