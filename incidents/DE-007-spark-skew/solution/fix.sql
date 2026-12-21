CREATE OR REPLACE VIEW partials AS
SELECT event_id%8 bucket,origin,count(*) n FROM events GROUP BY 1,2;
CREATE OR REPLACE VIEW rebuilt AS SELECT origin,sum(n) n FROM partials GROUP BY origin;
CREATE OR REPLACE VIEW candidate AS SELECT bucket,sum(n) load_rows FROM partials GROUP BY bucket;
