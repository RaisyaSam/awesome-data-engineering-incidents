SELECT p.next_token AS outstanding,max(a.status) AS response,
6-(SELECT count(*) FROM live) AS shortfall FROM pages p
JOIN attempts a ON a.token=p.next_token
WHERE (SELECT count(*) FROM live)<6 GROUP BY 1;
