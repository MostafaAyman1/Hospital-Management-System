-- M3 / MR-07: one patient account per email address.
-- Safe on the seed data (all emails are distinct). On a live database, remove
-- duplicate rows first:  SELECT email, COUNT(*) FROM patreg GROUP BY email HAVING COUNT(*) > 1;
ALTER TABLE `patreg` ADD UNIQUE KEY `uq_patreg_email` (`email`);
