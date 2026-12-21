INSERT INTO published SELECT 'active',account,plan FROM changes
QUALIFY row_number() OVER(PARTITION BY account ORDER BY updated_second DESC,file_pos)=1;
