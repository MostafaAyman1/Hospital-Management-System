-- M5 / MR-14: waiting list for fully booked doctor slots.
-- Also enforces "one active appointment per doctor slot" in the database (race-safe booking).

CREATE TABLE IF NOT EXISTS `waitlisttb` (
  `wid` INT(11) NOT NULL AUTO_INCREMENT,
  `pid` INT(11) NOT NULL,
  `doctor` VARCHAR(50) NOT NULL,
  `appdate` DATE NOT NULL,
  `apptime` TIME NOT NULL,
  `status` ENUM('waiting','promoted','left','expired') NOT NULL DEFAULT 'waiting',
  `created_at` TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  `promoted_appointment_id` INT(11) NULL,
  -- NULL unless the entry is waiting, so the UNIQUE key only applies to active entries
  `active_key` VARCHAR(120) AS (IF(`status` = 'waiting',
                 CONCAT(`pid`, '|', `doctor`, '|', `appdate`, '|', `apptime`), NULL)) PERSISTENT,
  PRIMARY KEY (`wid`),
  UNIQUE KEY `uq_waitlist_active` (`active_key`),
  KEY `ix_waitlist_slot` (`doctor`, `appdate`, `apptime`, `status`, `created_at`),
  KEY `ix_waitlist_pid` (`pid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

ALTER TABLE `appointmenttb` ENGINE=InnoDB;

ALTER TABLE `appointmenttb`
  ADD COLUMN `active_slot` VARCHAR(100) AS (IF(`userStatus` = 1 AND `doctorStatus` = 1,
                 CONCAT(`doctor`, '|', `appdate`, '|', `apptime`), NULL)) PERSISTENT,
  ADD UNIQUE KEY `uq_active_slot` (`active_slot`);
