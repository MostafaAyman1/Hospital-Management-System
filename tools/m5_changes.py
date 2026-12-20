"""Milestone 5 changes: waiting list (MR-14) and preventive refactoring (MR-13, MR-08).
Run: python tools/m5_changes.py MR-13 MR-14 MR-08
"""
import re
import sys
from pathlib import Path

from patch import _read, _write, sub

ROOT = Path(__file__).resolve().parent.parent

ALERT_FN = """
// Show a message with the browser alert (escaped for a JS string).
function hms_alert($m){ echo "<script>alert('".str_replace(["\\\\","'","\\r","\\n"],["\\\\\\\\","\\\\'"," "," "],$m)."');</script>"; }
"""


# ------------------------------------------------------------------ MR-13 preventive
def mr13():
    """One DB connection (include/db.php) instead of 22 copies; delete dead duplicated code."""
    conn = 'mysqli_connect("localhost","root","","myhmsdb")'
    for path in sorted(ROOT.glob("*.php")):
        s = _read(path)
        if conn not in s:
            continue
        nl = "\r\n" if "\r\n" in s else "\n"
        s = s.replace(conn, "db()")
        # make sure the helper is loaded before the first use
        i = s.index("<?php") + len("<?php")
        s = s[:i] + nl + "require_once(__DIR__.'/include/db.php'); // MR-13: single shared connection" + s[i:]
        _write(path, s)
    # dead handlers: update_data writes a column that does not exist (payment) and redirects to a
    # missing page; doc_sub inserts into a non-existent column (name) / redirects to adddoc.php;
    # display_admin_panel() is a 150-line HTML copy that nothing calls.
    for f in ["func.php", "func1.php", "func2.php", "func3.php", "newfunc.php"]:
        s = _read(ROOT / f)
        nl = "\r\n" if "\r\n" in s else "\n"
        t = s.replace("\r\n", "\n")
        t = re.sub(r"\nif\(isset\(\$_POST\['update_data'\]\)\)\n\{.*?\n\}\n", "\n", t, flags=re.S)
        t = re.sub(r"\nif\(isset\(\$_POST\['doc_sub'\]\)\)\n\{.*?\n\}\n", "\n", t, flags=re.S)
        t = re.sub(r"\nfunction display_admin_panel\(\)\{.*?\n\}\n", "\n", t, flags=re.S)
        # commented-out copies of old functions
        t = re.sub(r"\n(?://[^\n]*\n){4,}", "\n", t)
        if f in ("func1.php", "func3.php"):  # display_docs() reading the non-existent column 'name'
            t = re.sub(r"\nfunction display_docs\(\)\n\{.*?\n\}\n", "\n", t, flags=re.S)
        t = re.sub(r"\n{3,}", "\n\n", t)
        _write(ROOT / f, t.replace("\n", nl))


# ------------------------------------------------------------------ MR-14 waiting list
def mr14():
    # --- patient panel: booking / cancel go through include/appointments.php
    s = _read(ROOT / "admin-panel.php").replace("\r\n", "\n")
    start = s.index("if(isset($_POST['app-submit']))")
    end = s.index("\n\n\n", s.index("if(isset($_GET['cancel']))"))
    new_block = ALERT_FN + """
// M5: booking, cancellation and the waiting list use the shared appointment service
require_once('include/appointments.php');
expire_waitlist();
$notice = '';

if(isset($_POST['app-submit']))
{
  // the fee is taken from the doctor's record, not from the (editable) form field
  $r = book_appointment((int)$pid, $_POST['doctor'] ?? '', $_POST['appdate'] ?? '', $_POST['apptime'] ?? '');
  hms_alert($r['msg']);
  if(!empty($r['full'])){
    $notice = '<div class="alert alert-warning d-flex flex-wrap align-items-center justify-content-between" role="alert">'
      .'<span><b>'.e($_POST['doctor']).'</b> is fully booked on '.e($_POST['appdate']).' at '.e(substr($_POST['apptime'],0,5)).'.'
      .' Join the waiting list and the slot is booked for you automatically if it is cancelled.</span>'
      .'<form method="post" action="admin-panel.php" class="m-0">'
      .'<input type="hidden" name="doctor" value="'.e($_POST['doctor']).'">'
      .'<input type="hidden" name="appdate" value="'.e($_POST['appdate']).'">'
      .'<input type="hidden" name="apptime" value="'.e($_POST['apptime']).'">'
      .'<button type="submit" name="join-waitlist" value="1" class="btn btn-warning btn-sm mt-2 mt-md-0">Join waiting list</button>'
      .'</form></div>';
  }
}

if(isset($_POST['join-waitlist']))
{
  $r = join_waitlist((int)$pid, $_POST['doctor'] ?? '', $_POST['appdate'] ?? '', $_POST['apptime'] ?? '');
  hms_alert($r['msg']);
}

if(isset($_GET['cancel']))
{
  $r = cancel_appointment((int)($_GET['ID'] ?? 0), 'patient', (int)$pid);
  hms_alert($r['msg']);
}

if(isset($_GET['leave_wait']))
{
  $r = leave_waitlist((int)$_GET['leave_wait'], (int)$pid);
  hms_alert($r['msg']);
}
"""
    s = s[:start] + new_block.lstrip("\n") + s[end:]
    # notice under the welcome title
    s = s.replace("""    <div class="row">
  <div class="col-md-4" style="max-width:25%; margin-top: 3%">""", """    <?php echo $notice; ?>
    <div class="row">
  <div class="col-md-4" style="max-width:25%; margin-top: 3%">""", 1)
    # new tab in the menu
    s = s.replace("""aria-controls="home">Prescriptions</a>""",
                  """aria-controls="home">Prescriptions</a>
      <a class="list-group-item list-group-item-action" href="#list-wait" id="list-wait-list" role="tab" data-toggle="list" aria-controls="home">My Waiting List</a>""", 1)
    # new tab pane before the dead placeholder panes
    pane = """
      <div class="tab-pane fade" id="list-wait" role="tabpanel" aria-labelledby="list-wait-list">
        <h5 class="mb-3">My Waiting List</h5>
        <div class="table-responsive">
        <table class="table table-hover">
          <thead><tr><th scope="col">Doctor</th><th scope="col">Date</th><th scope="col">Time</th>
                     <th scope="col">Status</th><th scope="col">Action</th></tr></thead>
          <tbody>
          <?php $wl = patient_waitlist((int)$pid);
                if(!$wl){ echo '<tr><td colspan="5" class="text-muted">You are not on any waiting list. When a slot is fully booked, the booking form offers to add you.</td></tr>'; }
                foreach($wl as $w){ ?>
            <tr>
              <td><?php echo e($w['doctor']); ?></td>
              <td><?php echo e($w['appdate']); ?></td>
              <td><?php echo e(substr($w['apptime'],0,5)); ?></td>
              <td><?php echo e($w['label']); ?></td>
              <td><?php if($w['status']==='waiting'){ ?>
                <a href="admin-panel.php?leave_wait=<?php echo (int)$w['wid']; ?>" class="btn btn-outline-danger btn-sm"
                   onclick="return confirm('Leave this waiting list?')">Leave</a>
              <?php } else { echo '-'; } ?></td>
            </tr>
          <?php } ?>
          </tbody>
        </table>
        </div>
      </div>

      <div class="tab-pane fade" id="list-messages\""""
    s = s.replace("""
      <div class="tab-pane fade" id="list-messages\"""", pane, 1)
    # booking form: booked times stay selectable so the patient can join their waiting list
    s = s.replace("""                                o.disabled = true; o.textContent += ' (booked)'; n++;
                                if (sel.value === o.value) sel.selectedIndex = 0;""",
                  """                                o.textContent += ' (booked)'; n++;""", 1)
    s = s.replace("""times are already booked for this doctor on this day.'""",
                  """times are already booked for this doctor on this day - choosing one lets you join its waiting list.'""", 1)
    _write(ROOT / "admin-panel.php", s.replace("\n", "\r\n"))

    # --- doctor panel: cancellation also promotes the waiting list
    sub("doctor-panel.php", """if(isset($_GET['cancel']))
  {
    $query=mysqli_query($con,"update appointmenttb set doctorStatus='0' where ID = '".intval($_GET['ID'])."' and doctor = '".mysqli_real_escape_string($con, $doctor)."'");
    if($query && mysqli_affected_rows($con) == 1)
    {
      echo "<script>alert('Your appointment successfully cancelled');</script>";
    }
  }""", """// M5: doctor cancellations go through the shared service, which promotes the waiting list
require_once('include/appointments.php');
if(isset($_GET['cancel']))
  {
    $r = cancel_appointment((int)($_GET['ID'] ?? 0), 'doctor', $doctor);
    echo "<script>alert('".addslashes($r['msg'])."');</script>";
  }""")

    # --- admin panel: waiting-list overview
    sub("admin-panel1.php", """aria-controls="home">Queries</a>""", """aria-controls="home">Queries</a>
      <a class="list-group-item list-group-item-action" href="#list-wait" id="list-wait-list"  role="tab" data-toggle="list" aria-controls="home">Waiting List</a>""")
    sub("admin-panel1.php", """       <div class="tab-pane fade" id="list-mes" role="tabpanel" aria-labelledby="list-mes-list">""",
        """       <div class="tab-pane fade" id="list-wait" role="tabpanel" aria-labelledby="list-wait-list">
        <?php require_once('include/appointments.php'); expire_waitlist(); ?>
        <div class="table-responsive">
        <table class="table table-hover">
          <thead><tr><th scope="col">#</th><th scope="col">Patient</th><th scope="col">Contact</th>
            <th scope="col">Doctor</th><th scope="col">Date</th><th scope="col">Time</th>
            <th scope="col">Status</th><th scope="col">Joined</th></tr></thead>
          <tbody>
          <?php foreach(all_waitlist() as $w){ ?>
            <tr><td><?php echo (int)$w['wid']; ?></td>
                <td><?php echo e($w['fname'].' '.$w['lname']); ?></td>
                <td><?php echo e($w['contact']); ?></td>
                <td><?php echo e($w['doctor']); ?></td>
                <td><?php echo e($w['appdate']); ?></td>
                <td><?php echo e(substr($w['apptime'],0,5)); ?></td>
                <td><?php echo e(ucfirst($w['status'])); ?></td>
                <td><?php echo e(substr($w['created_at'],0,16)); ?></td></tr>
          <?php } ?>
          </tbody>
        </table>
        </div>
      </div>

       <div class="tab-pane fade" id="list-mes" role="tabpanel" aria-labelledby="list-mes-list">""")


# ------------------------------------------------------------------ MR-08 SQL injection
def mr08():
    """Prepared statements for the remaining request-driven queries."""
    reps = {
        "search.php": [("""$query="select * from appointmenttb where contact='$contact' and doctor='$docname';";
 $result=mysqli_query($con,$query);""", """$stmt=$con->prepare("select * from appointmenttb where contact=? and doctor=?"); // MR-08
 $stmt->bind_param('ss',$contact,$docname); $stmt->execute(); $result=$stmt->get_result();""")],
        "appsearch.php": [("""$query = "select * from appointmenttb where contact= '$contact';";
  $result = mysqli_query($con,$query);""", """$stmt = $con->prepare("select * from appointmenttb where contact=?"); // MR-08
  $stmt->bind_param('s',$contact); $stmt->execute(); $result = $stmt->get_result();""")],
        "patientsearch.php": [("""$query = "select * from patreg where contact= '$contact'";
  $result = mysqli_query($con,$query);""", """$stmt = $con->prepare("select * from patreg where contact=?"); // MR-08
  $stmt->bind_param('s',$contact); $stmt->execute(); $result = $stmt->get_result();""")],
        "doctorsearch.php": [("""$query = "select * from doctb where email= '$contact'";
  $result = mysqli_query($con,$query);""", """$stmt = $con->prepare("select * from doctb where email=?"); // MR-08
  $stmt->bind_param('s',$contact); $stmt->execute(); $result = $stmt->get_result();""")],
        "messearch.php": [("""$query = "select * from contact where contact= '$contact'";
  $result = mysqli_query($con,$query);""", """$stmt = $con->prepare("select * from contact where contact=?"); // MR-08
  $stmt->bind_param('s',$contact); $stmt->execute(); $result = $stmt->get_result();""")],
        "admin-panel1.php": [("""  $query="delete from doctb where email='$demail';";
  $result=mysqli_query($con,$query);
  if($result)""", """  $stmt=$con->prepare("delete from doctb where email=?"); // MR-08
  $stmt->bind_param('s',$demail); $stmt->execute();
  if($stmt->affected_rows > 0)""")],
        "prescribe.php": [("""  $query=mysqli_query($con,"insert into prestb(doctor,pid,ID,fname,lname,appdate,apptime,disease,allergy,prescription) values ('$doctor','$pid','$ID','$fname','$lname','$appdate','$apptime','$disease','$allergy','$prescription')");""",
                           """  // MR-08: prepared statement; and the appointment must belong to this doctor
  $own=$con->prepare("select ID from appointmenttb where ID=? and doctor=?");
  $own->bind_param('is',$ID,$doctor); $own->execute();
  $query=false;
  if($own->get_result()->num_rows===1){
    $stmt=$con->prepare("insert into prestb(doctor,pid,ID,fname,lname,appdate,apptime,disease,allergy,prescription) values (?,?,?,?,?,?,?,?,?,?)");
    $stmt->bind_param('siisssssss',$doctor,$pid,$ID,$fname,$lname,$appdate,$apptime,$disease,$allergy,$prescription);
    $query=$stmt->execute();
  }""")],
        "contact.php": [("""	$query="insert into contact(name,email,contact,message) values('$name','$email','$contact','$message');";
	$result = mysqli_query($con,$query);""", """	$stmt=$con->prepare("insert into contact(name,email,contact,message) values(?,?,?,?)"); // MR-08
	$stmt->bind_param('ssss',$name,$email,$contact,$message);
	$result = $stmt->execute();""")],
    }
    for f, pairs in reps.items():
        for old, new in pairs:
            sub(f, old, new)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        globals()[arg.lower().replace("-", "")]()
        print("applied", arg)
