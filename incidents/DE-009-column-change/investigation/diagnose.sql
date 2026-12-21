SELECT site,version_id,cartons,carton_count,qty FROM supply JOIN live USING(site)
WHERE qty IS DISTINCT FROM coalesce(cartons,carton_count);
