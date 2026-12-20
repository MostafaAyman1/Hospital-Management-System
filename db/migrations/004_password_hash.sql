-- M4 / MR-09: room for bcrypt hashes (60 chars; 255 leaves room for future algorithms).
-- Existing plain-text passwords are upgraded to hashes on each user's next login
-- (see include/passwords.php), so no user is locked out.
ALTER TABLE `patreg`  MODIFY `password` VARCHAR(255) NOT NULL, MODIFY `cpassword` VARCHAR(255) NOT NULL DEFAULT '';
ALTER TABLE `doctb`   MODIFY `password` VARCHAR(255) NOT NULL;
ALTER TABLE `admintb` MODIFY `password` VARCHAR(255) NOT NULL;
