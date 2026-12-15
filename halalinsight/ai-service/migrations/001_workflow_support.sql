-- Non-destructive migration for halalinsight_db. Run ONCE (MySQL has no ADD COLUMN IF NOT EXISTS).
-- Back up first:  mysqldump -u root -p halalinsight_db > backup.sql
USE halalinsight_db;

-- 1. products: workflow tracking, traceability, duplicate protection
ALTER TABLE products
  ADD COLUMN raw_ocr_text     MEDIUMTEXT NULL,
  ADD COLUMN translated_text  MEDIUMTEXT NULL,
  ADD COLUMN image_sha256     CHAR(64)   NULL,
  ADD COLUMN workflow_status  ENUM('Submitted','Processing','Awaiting Verification',
                                   'Rejected Non-Halal','Rejected By Staff','Completed','Failed')
                              NOT NULL DEFAULT 'Submitted',
  ADD COLUMN thread_id        VARCHAR(64) NULL,
  ADD COLUMN attempt          INT NOT NULL DEFAULT 1,
  ADD COLUMN error_message    TEXT NULL,
  ADD COLUMN updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  MODIFY COLUMN category      VARCHAR(255) NULL,
  ADD UNIQUE KEY uq_distributor_image (distributor_id, image_sha256);  -- NULLs (old rows) are allowed

-- Backfill workflow_status for rows created before this migration
SET SQL_SAFE_UPDATES = 0;
UPDATE products SET workflow_status = CASE
    WHEN overall_status = 'Non-Halal' THEN 'Rejected Non-Halal'
    WHEN overall_status = 'Doubtful'  THEN 'Awaiting Verification'
    ELSE 'Completed' END
WHERE overall_status IS NOT NULL;
SET SQL_SAFE_UPDATES = 1;

-- 2. staff_verification: a 'Pending' state, and no decision timestamp until a decision exists
ALTER TABLE staff_verification
  MODIFY COLUMN verification_result ENUM('Pending','Approved','Rejected') NOT NULL DEFAULT 'Pending',
  MODIFY COLUMN verified_date TIMESTAMP NULL DEFAULT NULL,
  ADD COLUMN requested_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

-- 3. recommendations: record whether text came from the LLM or the deterministic fallback
ALTER TABLE recommendations
  ADD COLUMN source     VARCHAR(20)  NOT NULL DEFAULT 'llm',
  ADD COLUMN model_name VARCHAR(100) NULL;
