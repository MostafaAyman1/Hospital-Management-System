"""Milestone 3 corrective fixes, one function per maintenance request.

Run:  python tools/m3_fixes.py MR-01   (applies only that fix)
Kept in the repo as a record of exactly what each defect fix changed.
"""
import sys

from patch import doctype_before_html as dt, sub


def mr01():
    sub('func2.php', """    if($result){
        $_SESSION['username']""", """    if($result){
        // MR-01: keep the new patient's id in the session (was read from an undefined $row)
        $_SESSION['pid'] = mysqli_insert_id($con);
        $_SESSION['username']""")
    sub('func2.php', """        header("Location:admin-panel.php");
    } 

    $query1 = "select * from patreg;";
    $result1 = mysqli_query($con,$query1);
    if($result1){
      $_SESSION['pid'] = $row['pid'];
    }
""", """        header("Location:admin-panel.php");
        exit;
    }
""")


def mr02():
    sub('admin-panel.php', """select apptime from appointmenttb where doctor='$doctor' and appdate='$appdate' and apptime='$apptime'\"""",
        """select apptime from appointmenttb where doctor='$doctor' and appdate='$appdate' and apptime='$apptime' and userStatus='1' and doctorStatus='1'\"""")


def mr03():
    sub('admin-panel.php', """where fname ='$fname' and lname='$lname';\"""", """where pid ='$pid';\"""")


def mr04():
    dt('admin-panel.php')
    sub('admin-panel.php', """<?php
include('func.php');
include('newfunc.php');
$con=mysqli_connect("localhost","root","","myhmsdb");
""", """<?php
include('func.php');
include('newfunc.php');
require_once('include/session.php');
$con=mysqli_connect("localhost","root","","myhmsdb");
require_patient(); // MR-04: no dashboard without a logged-in patient
""")
    dt('doctor-panel.php')
    sub('doctor-panel.php', """<?php
include('func1.php');
$con=mysqli_connect("localhost","root","","myhmsdb");
$doctor = $_SESSION['dname'];""", """<?php
include('func1.php');
require_once('include/session.php');
$con=mysqli_connect("localhost","root","","myhmsdb");
$doctor = require_doctor(); // MR-04""")
    dt('admin-panel1.php')
    sub('admin-panel1.php', """<?php
$con=mysqli_connect("localhost","root","","myhmsdb");
""", """<?php
require_once('include/session.php');
require_admin(); // MR-04: the admin panel was reachable without logging in
$con=mysqli_connect("localhost","root","","myhmsdb");
""")
    sub('func3.php', """		$_SESSION['username']=$username;
		header("Location:admin-panel1.php");""", """		$_SESSION['username']=$username;
		$_SESSION['admin']=$username; // MR-04: explicit admin role flag
		header("Location:admin-panel1.php");""")
    dt('prescribe.php')
    sub('prescribe.php', """<?php
include('func1.php');""", """<?php
include('func1.php');
require_once('include/session.php');
require_doctor(); // MR-04""")
    sub('search.php', """<?php
session_start();
$con""", """<?php
require_once('include/session.php');
require_doctor(); // MR-04
$con""")
    for f in ['appsearch.php', 'patientsearch.php', 'doctorsearch.php', 'messearch.php']:
        sub(f, """<!DOCTYPE html>
 <?php #include("func.php");?>""", """<?php require_once('include/session.php'); require_admin(); // MR-04 ?>
<!DOCTYPE html>""")


def mr05():
    sub('admin-panel.php', """update appointmenttb set userStatus='0' where ID = '".$_GET['ID']."'");
    if($query)""", """update appointmenttb set userStatus='0' where ID = '".intval($_GET['ID'])."' and pid = '".intval($pid)."'");
    if($query && mysqli_affected_rows($con) == 1)""")
    sub('doctor-panel.php', """update appointmenttb set doctorStatus='0' where ID = '".$_GET['ID']."'");
    if($query)""", """update appointmenttb set doctorStatus='0' where ID = '".intval($_GET['ID'])."' and doctor = '".mysqli_real_escape_string($con, $doctor)."'");
    if($query && mysqli_affected_rows($con) == 1)""")


def mr06():
    sub('admin-panel1.php', """onclick="confirm('do you really want to delete?')\"""",
        """onclick="return confirm('do you really want to delete?')\"""")


def mr07():
    sub('func2.php', """  if($password==$cpassword){
  	$query="insert into""", """  // MR-07: refuse an email that is already registered (login needs exactly one row)
  $dup = mysqli_query($con, "select pid from patreg where email='".mysqli_real_escape_string($con, $email)."'");
  if(mysqli_num_rows($dup) > 0){
    echo("<script>alert('This email is already registered. Please log in or use another email.');
          window.location.href = 'index.php';</script>");
    exit;
  }
  if($password==$cpassword){
  	$query="insert into""")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        globals()[arg.lower().replace("-", "")]()
        print("applied", arg)
