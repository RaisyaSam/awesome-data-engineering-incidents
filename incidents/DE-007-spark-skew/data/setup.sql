CREATE TABLE events AS SELECT i event_id,if(i<9000,0,1+i%7) origin FROM range(10000) t(i);
CREATE TABLE expected AS SELECT i bucket,1250 load_rows FROM range(8) t(i);
