DELETE FROM published WHERE slice='active';
INSERT INTO published SELECT 'active', * FROM candidate;
