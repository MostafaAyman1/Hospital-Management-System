<?php
/**
 * Appointment service: slot validation, booking, cancellation and waiting list.
 *
 * Before M5 this logic was copied inside admin-panel.php (patient) and
 * doctor-panel.php (doctor).  It is now in one place so that the waiting-list
 * promotion runs for every kind of cancellation (MR-13, MR-14).
 *
 * All functions return ['ok' => bool, 'msg' => string, ...].
 */
require_once __DIR__ . '/db.php';

const HMS_TIME_SLOTS = ['08:00:00', '10:00:00', '12:00:00', '14:00:00', '16:00:00'];

/* ------------------------------------------------------------------ validation */

/** Validate doctor / date / time. Returns [error|null, doctorRow|null]. */
function validate_slot(string $doctor, string $date, string $time): array
{
    $doc = db_one('SELECT username, spec, docFees FROM doctb WHERE username = ?', [$doctor]);
    if (!$doc) {
        return ['Please choose a valid doctor.', null];
    }
    $d = DateTime::createFromFormat('Y-m-d', $date);
    if (!$d || $d->format('Y-m-d') !== $date) {
        return ['Please choose a valid date.', null];
    }
    if (!in_array($time, HMS_TIME_SLOTS, true)) {
        return ['Please choose one of the listed time slots.', null];
    }
    if (strtotime("$date $time") <= time()) {
        return ['Select a time or date in the future!', null];
    }
    return [null, $doc];
}

/** The active appointment holding a slot, or null when the slot is free. */
function slot_holder(string $doctor, string $date, string $time): ?array
{
    return db_one(
        'SELECT ID, pid FROM appointmenttb
          WHERE doctor = ? AND appdate = ? AND apptime = ? AND userStatus = 1 AND doctorStatus = 1',
        [$doctor, $date, $time]
    );
}

/** Times already taken for a doctor on a date (used to hide them in the booking form). */
function booked_times(string $doctor, string $date): array
{
    $rows = db_all(
        'SELECT apptime FROM appointmenttb WHERE doctor = ? AND appdate = ? AND userStatus = 1 AND doctorStatus = 1',
        [$doctor, $date]
    );
    return array_column($rows, 'apptime');
}

/* ------------------------------------------------------------------ booking */

function patient_row(int $pid): ?array
{
    return db_one('SELECT pid, fname, lname, gender, email, contact FROM patreg WHERE pid = ?', [$pid]);
}

/** Insert an active appointment for a patient (no checks; callers validate). */
function insert_appointment(array $p, array $doc, string $date, string $time): int
{
    db_exec(
        'INSERT INTO appointmenttb (pid, fname, lname, gender, email, contact, doctor, docFees, appdate, apptime, userStatus, doctorStatus)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1)',
        [(int) $p['pid'], $p['fname'], $p['lname'], $p['gender'], $p['email'], $p['contact'],
         $doc['username'], (int) $doc['docFees'], $date, $time]
    );
    return (int) db()->insert_id;
}

function book_appointment(int $pid, string $doctor, string $date, string $time): array
{
    [$err, $doc] = validate_slot($doctor, $date, $time);
    if ($err) {
        return ['ok' => false, 'msg' => $err];
    }
    $patient = patient_row($pid);
    if (!$patient) {
        return ['ok' => false, 'msg' => 'Please log in again.'];
    }
    if (slot_holder($doctor, $date, $time)) {
        return ['ok' => false, 'full' => true,
                'msg' => 'This slot is already booked. You can join the waiting list and you will get the slot automatically if it is cancelled.'];
    }
    try {
        $id = insert_appointment($patient, $doc, $date, $time);
    } catch (mysqli_sql_exception $ex) {
        // uq_active_slot: another patient booked the slot a moment ago
        return ['ok' => false, 'full' => true, 'msg' => 'This slot was just booked by someone else. You can join the waiting list.'];
    }
    return ['ok' => true, 'id' => $id, 'msg' => 'Your appointment successfully booked'];
}

/* ------------------------------------------------------------------ cancellation */

/**
 * Cancel an appointment. $by = 'patient' (owner = pid) or 'doctor' (owner = doctor username).
 * The ownership condition prevents cancelling other people's appointments (MR-05).
 * When the slot becomes free, the first waiting patient is promoted (MR-14).
 */
function cancel_appointment(int $id, string $by, $owner): array
{
    $col = $by === 'doctor' ? 'doctorStatus' : 'userStatus';
    $ownerCol = $by === 'doctor' ? 'doctor' : 'pid';
    $db = db();
    $db->begin_transaction();
    try {
        $appt = db_one(
            "SELECT ID, doctor, appdate, apptime FROM appointmenttb
              WHERE ID = ? AND $ownerCol = ? AND userStatus = 1 AND doctorStatus = 1 FOR UPDATE",
            [$id, $by === 'doctor' ? (string) $owner : (int) $owner]
        );
        if (!$appt) {
            $db->rollback();
            return ['ok' => false, 'msg' => 'Appointment not found or already cancelled.'];
        }
        db_exec("UPDATE appointmenttb SET $col = 0 WHERE ID = ?", [$id]);
        $promoted = promote_from_waitlist($appt['doctor'], $appt['appdate'], $appt['apptime']);
        $db->commit();
    } catch (Throwable $ex) {
        $db->rollback();
        return ['ok' => false, 'msg' => 'Unable to cancel. Please try again.'];
    }
    $msg = $by === 'doctor' ? 'Appointment successfully cancelled' : 'Your appointment successfully cancelled';
    if ($promoted) {
        $msg .= '. The slot was given to the next patient on the waiting list.';
    }
    return ['ok' => true, 'msg' => $msg, 'promoted' => $promoted];
}

/* ------------------------------------------------------------------ waiting list */

/** Mark waiting entries for past slots as expired. */
function expire_waitlist(): void
{
    db_exec("UPDATE waitlisttb SET status = 'expired'
              WHERE status = 'waiting' AND TIMESTAMP(appdate, apptime) <= NOW()");
}

/**
 * Give a freed slot to the earliest waiting patient (FIFO by created_at, wid).
 * Must be called inside a transaction. Returns the promoted wid or null.
 */
function promote_from_waitlist(string $doctor, string $date, string $time): ?int
{
    if (strtotime("$date $time") <= time()) {
        return null;
    }
    $entries = db_all(
        "SELECT w.wid, w.pid FROM waitlisttb w
          WHERE w.doctor = ? AND w.appdate = ? AND w.apptime = ? AND w.status = 'waiting'
          ORDER BY w.created_at, w.wid FOR UPDATE",
        [$doctor, $date, $time]
    );
    $doc = db_one('SELECT username, docFees FROM doctb WHERE username = ?', [$doctor]);
    foreach ($entries as $w) {
        $patient = patient_row((int) $w['pid']);
        if (!$patient || !$doc) {           // patient or doctor deleted: skip, mark expired
            db_exec("UPDATE waitlisttb SET status = 'expired' WHERE wid = ?", [(int) $w['wid']]);
            continue;
        }
        $apptId = insert_appointment($patient, $doc, $date, $time);
        db_exec("UPDATE waitlisttb SET status = 'promoted', promoted_appointment_id = ? WHERE wid = ?",
                [$apptId, (int) $w['wid']]);
        return (int) $w['wid'];
    }
    return null;
}

function join_waitlist(int $pid, string $doctor, string $date, string $time): array
{
    [$err] = validate_slot($doctor, $date, $time);
    if ($err) {
        return ['ok' => false, 'msg' => $err];
    }
    if (!patient_row($pid)) {
        return ['ok' => false, 'msg' => 'Please log in again.'];
    }
    $holder = slot_holder($doctor, $date, $time);
    if (!$holder) {
        return ['ok' => false, 'msg' => 'This slot is free - please book it directly.'];
    }
    if ((int) $holder['pid'] === $pid) {
        return ['ok' => false, 'msg' => 'You already have this appointment.'];
    }
    try {
        db_exec('INSERT INTO waitlisttb (pid, doctor, appdate, apptime) VALUES (?, ?, ?, ?)',
                [$pid, $doctor, $date, $time]);
    } catch (mysqli_sql_exception $ex) {      // uq_waitlist_active
        return ['ok' => false, 'msg' => 'You are already on the waiting list for this slot.'];
    }
    $pos = waitlist_position((int) db()->insert_id);
    return ['ok' => true, 'msg' => "You joined the waiting list. Your position: #$pos"];
}

function leave_waitlist(int $wid, int $pid): array
{
    $n = db_exec("UPDATE waitlisttb SET status = 'left' WHERE wid = ? AND pid = ? AND status = 'waiting'", [$wid, $pid]);
    return $n ? ['ok' => true, 'msg' => 'You left the waiting list.']
              : ['ok' => false, 'msg' => 'Waiting-list entry not found.'];
}

function waitlist_position(int $wid): int
{
    $row = db_one(
        "SELECT COUNT(*) AS pos FROM waitlisttb a JOIN waitlisttb w
            ON a.doctor = w.doctor AND a.appdate = w.appdate AND a.apptime = w.apptime
         WHERE w.wid = ? AND a.status = 'waiting'
           AND (a.created_at < w.created_at OR (a.created_at = w.created_at AND a.wid <= w.wid))",
        [$wid]
    );
    return (int) ($row['pos'] ?? 0);
}

/** A patient's waiting-list entries with a human-readable status. */
function patient_waitlist(int $pid): array
{
    $rows = db_all('SELECT wid, doctor, appdate, apptime, status, created_at FROM waitlisttb
                     WHERE pid = ? ORDER BY appdate DESC, apptime DESC, wid DESC', [$pid]);
    foreach ($rows as &$r) {
        $r['label'] = match ($r['status']) {
            'waiting'  => 'Waiting (position #' . waitlist_position((int) $r['wid']) . ')',
            'promoted' => 'Promoted - appointment booked',
            'left'     => 'Left the list',
            default    => 'Expired',
        };
    }
    return $rows;
}

function all_waitlist(): array
{
    return db_all("SELECT w.wid, w.pid, p.fname, p.lname, p.contact, w.doctor, w.appdate, w.apptime,
                          w.status, w.created_at
                     FROM waitlisttb w LEFT JOIN patreg p ON p.pid = w.pid
                    ORDER BY w.appdate DESC, w.apptime, w.created_at");
}
