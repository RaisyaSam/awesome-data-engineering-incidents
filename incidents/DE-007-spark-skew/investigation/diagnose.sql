SELECT bucket,load_rows,round(load_rows/avg(load_rows) OVER(),2) AS load_ratio
FROM live ORDER BY load_rows DESC,bucket;
