<?php
/**
 * Session start + role guards (MR-04).
 *
 * The dashboards used to read $_SESSION blindly; opening admin-panel1.php or
 * doctor-panel.php without logging in showed the full panel.  Each protected page
 * now calls one guard at the top.
 */
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

function hms_redirect_login(string $page = 'index.php'): void
{
    header('Location: ' . $page);
    exit;
}

function require_patient(): int
{
    if (empty($_SESSION['pid'])) {
        hms_redirect_login('index1.php');
    }
    return (int) $_SESSION['pid'];
}

function require_doctor(): string
{
    if (empty($_SESSION['dname'])) {
        hms_redirect_login();
    }
    return (string) $_SESSION['dname'];
}

function require_admin(): string
{
    if (empty($_SESSION['admin'])) {
        hms_redirect_login();
    }
    return (string) $_SESSION['admin'];
}

/** Queue a message to be shown once after a redirect (Post/Redirect/Get). */
function flash(string $msg): void
{
    $_SESSION['flash'] = $msg;
}

function take_flash(): string
{
    $m = $_SESSION['flash'] ?? '';
    unset($_SESSION['flash']);
    return $m;
}
