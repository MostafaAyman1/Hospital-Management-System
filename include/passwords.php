<?php
/**
 * Password storage (MR-09, perfective / security).
 *
 * New passwords are stored with password_hash() (bcrypt).  Existing plain-text
 * passwords keep working: on the first successful login they are verified the old
 * way and immediately replaced by a hash ("rehash on login"), so no user is locked
 * out and no bulk migration of secrets is needed.
 */

function hms_hash_password(string $plain): string
{
    return password_hash($plain, PASSWORD_DEFAULT);
}

/**
 * Check $plain against the stored value and upgrade legacy plain-text values.
 *
 * @param mysqli $con       open connection
 * @param string $table     patreg | doctb | admintb
 * @param string $keyCol    column that identifies the row (email / username)
 * @param string $keyVal    its value
 */
function hms_verify_password(mysqli $con, string $plain, string $stored, string $table, string $keyCol, string $keyVal): bool
{
    if (password_get_info($stored)['algo'] !== null && password_get_info($stored)['algo'] !== 0) {
        $ok = password_verify($plain, $stored);
        if ($ok && password_needs_rehash($stored, PASSWORD_DEFAULT)) {
            hms_store_hash($con, $plain, $table, $keyCol, $keyVal);
        }
        return $ok;
    }
    // legacy plain-text value
    if ($stored !== '' && hash_equals($stored, $plain)) {
        hms_store_hash($con, $plain, $table, $keyCol, $keyVal);
        return true;
    }
    return false;
}

function hms_store_hash(mysqli $con, string $plain, string $table, string $keyCol, string $keyVal): void
{
    $allowed = ['patreg' => ['email'], 'doctb' => ['username', 'email'], 'admintb' => ['username']];
    if (!isset($allowed[$table]) || !in_array($keyCol, $allowed[$table], true)) {
        return;
    }
    $extra = $table === 'patreg' ? ", cpassword = ''" : '';
    $stmt = $con->prepare("UPDATE $table SET password = ?$extra WHERE $keyCol = ?");
    $hash = hms_hash_password($plain);
    $stmt->bind_param('ss', $hash, $keyVal);
    $stmt->execute();
}
