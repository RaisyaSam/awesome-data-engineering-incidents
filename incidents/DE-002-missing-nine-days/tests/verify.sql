SELECT count(DISTINCT service_day)=11 AND sum(riders)=1155
AND (SELECT last_day FROM checkpoint)=DATE '2026-01-11' FROM live;
