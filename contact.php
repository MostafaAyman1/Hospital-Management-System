<?php
require_once(__DIR__.'/include/db.php'); // MR-13: single shared connection 
$con=db();
if(isset($_POST['btnSubmit']))
{
	$name = $_POST['txtName'];
	$email = $_POST['txtEmail'];
	$contact = $_POST['txtPhone'];
	$message = $_POST['txtMsg'];

	$stmt=$con->prepare("insert into contact(name,email,contact,message) values(?,?,?,?)"); // MR-08
	$stmt->bind_param('ssss',$name,$email,$contact,$message);
	$result = $stmt->execute();
	
	if($result)
    {
    	echo '<script type="text/javascript">'; 
		echo 'alert("Message sent successfully!");'; 
		echo 'window.location.href = "contact.html";';
		echo '</script>';
    }
}