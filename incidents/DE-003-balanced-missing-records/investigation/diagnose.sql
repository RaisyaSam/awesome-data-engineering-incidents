WITH paid AS (SELECT transfer_id,count(*) n,sum(cents) amount FROM live GROUP BY transfer_id)
SELECT transfer_id,coalesce(n,0) payouts,coalesce(amount,0)-coalesce(cents,0) delta_cents
FROM instructions FULL JOIN paid USING(transfer_id)
WHERE n IS DISTINCT FROM 1 OR amount IS DISTINCT FROM cents ORDER BY transfer_id;
