SELECT count(DISTINCT sale_id)=1000 AND count(*)=1000
AND (SELECT min(n)=250 AND max(n)=250 FROM
(SELECT region,count(*) n FROM live GROUP BY region)) FROM live;
