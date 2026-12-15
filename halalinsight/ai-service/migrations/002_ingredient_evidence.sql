-- Non-destructive migration for halalinsight_db. Run ONCE, after 001.
-- Stores WHY each ingredient got its status (e.g. 'svm_haram_unconfirmed', 'keyword:gelatin',
-- 'ecode_not_in_reference'), so staff can see the reason during verification. Old rows stay NULL.
USE halalinsight_db;

ALTER TABLE ingredient_results
  ADD COLUMN evidence_source VARCHAR(100) NULL;
