<?php
/**
 * Single database connection and prepared-statement helpers (MR-13, MR-08).
 *
 * Every page used to open its own mysqli_connect('localhost','root','','myhmsdb')
 * and build SQL by concatenating request data.  Pages now include this file once
 * and use db_all() / db_one() / db_exec() with ? placeholders.
 *
 * Connection settings can be overridden with environment variables
 * (HMS_DB_HOST, HMS_DB_USER, HMS_DB_PASS, HMS_DB_NAME) without editing code.
 */
if (!defined('HMS_DB_LOADED')) {
    define('HMS_DB_LOADED', true);
    define('HMS_TIMEZONE', getenv('HMS_TIMEZONE') ?: 'Africa/Cairo');
    date_default_timezone_set(HMS_TIMEZONE);

    mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
    $con = mysqli_connect(
        getenv('HMS_DB_HOST') ?: 'localhost',
        getenv('HMS_DB_USER') ?: 'root',
        getenv('HMS_DB_PASS') ?: '',
        getenv('HMS_DB_NAME') ?: 'myhmsdb'
    );
    mysqli_set_charset($con, 'utf8mb4');

    function db(): mysqli
    {
        global $con;
        return $con;
    }

    /** Execute a statement with ? placeholders; returns mysqli_stmt. */
    function db_run(string $sql, array $params = []): mysqli_stmt
    {
        $stmt = db()->prepare($sql);
        if ($params) {
            $types = '';
            foreach ($params as $p) {
                $types .= is_int($p) ? 'i' : 's';
            }
            $stmt->bind_param($types, ...$params);
        }
        $stmt->execute();
        return $stmt;
    }

    /** All rows as associative arrays. */
    function db_all(string $sql, array $params = []): array
    {
        $res = db_run($sql, $params)->get_result();
        return $res ? $res->fetch_all(MYSQLI_ASSOC) : [];
    }

    /** First row or null. */
    function db_one(string $sql, array $params = []): ?array
    {
        $rows = db_all($sql, $params);
        return $rows[0] ?? null;
    }

    /** INSERT/UPDATE/DELETE; returns affected rows. */
    function db_exec(string $sql, array $params = []): int
    {
        return db_run($sql, $params)->affected_rows;
    }

    /** HTML-escape for output. */
    function e($value): string
    {
        return htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
    }
}
