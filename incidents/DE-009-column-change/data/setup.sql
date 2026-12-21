CREATE TABLE supply AS SELECT 1 version_id,'A' site,30 cartons
UNION ALL BY NAME SELECT 2 version_id,'B' site,45 carton_count;
CREATE TABLE expected AS FROM (VALUES ('A',30),('B',45)) e(site,qty);
