<?php
/**
 * MR-12 (perfective): booked times for a doctor on a date, as JSON.
 * Used by the booking form to mark taken slots before the patient submits.
 * GET slots.php?doctor=<username>&date=YYYY-MM-DD  ->  {"booked": ["10:00:00", ...]}
 */
require_once('include/session.php');
require_patient();
header('Content-Type: application/json');

$doctor = $_GET['doctor'] ?? '';
$date = $_GET['date'] ?? '';
if ($doctor === '' || !preg_match('/^\d{4}-\d{2}-\d{2}$/', $date)) {
    echo json_encode(['booked' => []]);
    exit;
}
$con = mysqli_connect("localhost", "root", "", "myhmsdb");
$stmt = $con->prepare("select apptime from appointmenttb
                        where doctor=? and appdate=? and userStatus='1' and doctorStatus='1'");
$stmt->bind_param('ss', $doctor, $date);
$stmt->execute();
$booked = array_column($stmt->get_result()->fetch_all(MYSQLI_ASSOC), 'apptime');
echo json_encode(['booked' => $booked]);
