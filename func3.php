<?php
require_once(__DIR__.'/include/db.php'); // MR-13: single shared connection
session_start();
$con=db();
if(isset($_POST['adsub'])){
	$username=$_POST['username1'];
	$password=$_POST['password2'];
	// MR-09: verify the (hashed) password
	require_once('include/passwords.php');
	$stmt=$con->prepare("select * from admintb where username=?");
	$stmt->bind_param('s',$username);
	$stmt->execute();
	$row=$stmt->get_result()->fetch_assoc();
	if($row && hms_verify_password($con,$password,$row['password'],'admintb','username',$row['username']))
	{
		$_SESSION['username']=$username;
		$_SESSION['admin']=$username; // MR-04: explicit admin role flag
		header("Location:admin-panel1.php");
	}
	else
		// header("Location:error2.php");
		echo("<script>alert('Invalid Username or Password. Try Again!');
          window.location.href = 'index.php';</script>");
}

