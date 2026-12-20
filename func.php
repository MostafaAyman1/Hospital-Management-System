<?php
require_once(__DIR__.'/include/db.php'); // MR-13: single shared connection
session_start();
$con=db();
if(isset($_POST['patsub'])){
	$email=$_POST['email'];
	$password=$_POST['password2'];
	// MR-09: look the patient up by email only, then verify the (hashed) password
	require_once('include/passwords.php');
	$stmt=$con->prepare("select * from patreg where email=?");
	$stmt->bind_param('s',$email);
	$stmt->execute();
	$row=$stmt->get_result()->fetch_assoc();
	if($row && hms_verify_password($con,$password,$row['password'],'patreg','email',$row['email']))
	{
		{
      $_SESSION['pid'] = $row['pid'];
      $_SESSION['username'] = $row['fname']." ".$row['lname'];
      $_SESSION['fname'] = $row['fname'];
      $_SESSION['lname'] = $row['lname'];
      $_SESSION['gender'] = $row['gender'];
      $_SESSION['contact'] = $row['contact'];
      $_SESSION['email'] = $row['email'];
    }
		header("Location:admin-panel.php");
	}
  else {
    echo("<script>alert('Invalid Username or Password. Try Again!');
          window.location.href = 'index1.php';</script>");
    // header("Location:error.php");
  }
		
}

?>