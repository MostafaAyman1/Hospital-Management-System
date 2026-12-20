<?php
require_once(__DIR__.'/include/db.php'); // MR-13: single shared connection
session_start();
$con=db();
if(isset($_POST['patsub1'])){
	$fname=$_POST['fname'];
  $lname=$_POST['lname'];
  $gender=$_POST['gender'];
  $email=$_POST['email'];
  $contact=$_POST['contact'];
	$password=$_POST['password'];
  $cpassword=$_POST['cpassword'];
  // MR-07: refuse an email that is already registered (login needs exactly one row)
  $dup = mysqli_query($con, "select pid from patreg where email='".mysqli_real_escape_string($con, $email)."'");
  if(mysqli_num_rows($dup) > 0){
    echo("<script>alert('This email is already registered. Please log in or use another email.');
          window.location.href = 'index.php';</script>");
    exit;
  }
  if($password==$cpassword){
    // MR-09: store a bcrypt hash; the confirmation copy (cpassword) is no longer kept
    require_once('include/passwords.php');
    $hash=hms_hash_password($password);
    $empty='';
    $stmt=$con->prepare("insert into patreg(fname,lname,gender,email,contact,password,cpassword) values (?,?,?,?,?,?,?)");
    $stmt->bind_param('sssssss',$fname,$lname,$gender,$email,$contact,$hash,$empty);
    $result=$stmt->execute();
    if($result){
        // MR-01: keep the new patient's id in the session (was read from an undefined $row)
        $_SESSION['pid'] = mysqli_insert_id($con);
        $_SESSION['username'] = $_POST['fname']." ".$_POST['lname'];
        $_SESSION['fname'] = $_POST['fname'];
        $_SESSION['lname'] = $_POST['lname'];
        $_SESSION['gender'] = $_POST['gender'];
        $_SESSION['contact'] = $_POST['contact'];
        $_SESSION['email'] = $_POST['email'];
        header("Location:admin-panel.php");
        exit;
    }

  }
  else{
    header("Location:error1.php");
  }
}

?>
