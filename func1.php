<?php
require_once(__DIR__.'/include/db.php'); // MR-13: single shared connection
session_start();
$con=db();
if(isset($_POST['docsub1'])){
	$dname=$_POST['username3'];
	$dpass=$_POST['password3'];
	// MR-09: verify the (hashed) password instead of comparing plain text in SQL
	require_once('include/passwords.php');
	$stmt=$con->prepare("select * from doctb where username=?");
	$stmt->bind_param('s',$dname);
	$stmt->execute();
	$row=$stmt->get_result()->fetch_assoc();
	if($row && hms_verify_password($con,$dpass,$row['password'],'doctb','username',$row['username']))
	{
    {
    
		      $_SESSION['dname']=$row['username'];
      
    }
		header("Location:doctor-panel.php");
	}
	else{
    // header("Location:error2.php");
    echo("<script>alert('Invalid Username or Password. Try Again!');
          window.location.href = 'index.php';</script>");
  }
}

  

?>