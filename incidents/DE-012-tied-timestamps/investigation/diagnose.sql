SELECT account,updated_second,first(plan ORDER BY file_pos) forward_winner,
first(plan ORDER BY file_pos DESC) reverse_winner FROM changes
GROUP BY account,updated_second HAVING count(DISTINCT plan)>1;
