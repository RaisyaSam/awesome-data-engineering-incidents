CREATE OR REPLACE VIEW candidate AS SELECT site, CASE
WHEN version_id=1 AND cartons IS NOT NULL AND carton_count IS NULL THEN cartons
WHEN version_id=2 AND carton_count IS NOT NULL AND cartons IS NULL THEN carton_count
ELSE error('Unknown or ambiguous supply contract') END qty FROM supply;
