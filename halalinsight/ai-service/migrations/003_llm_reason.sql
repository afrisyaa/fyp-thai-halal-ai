-- Non-destructive migration for halalinsight_db. Run ONCE, after 002.
-- Stores the LLM reviewer's one-sentence reason per ingredient (workflow/reasoning.py), so the halal officer
-- can read why the AI cleared or flagged an ingredient. Old rows stay NULL.
USE halalinsight_db;

ALTER TABLE ingredient_results
  ADD COLUMN llm_reason TEXT NULL;
