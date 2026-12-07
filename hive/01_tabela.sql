-- Execute com --hivevar silver_path=hdfs://... --hivevar db=eixao_sintetico_demo01
CREATE DATABASE IF NOT EXISTS ${hivevar:db};
USE ${hivevar:db};
CREATE EXTERNAL TABLE IF NOT EXISTS posts (
 post_key STRING, day_utc STRING, scope STRING, themes STRING, hashtags STRING,
 lang STRING, likes BIGINT, comments BIGINT, shares BIGINT, origin STRING,
 platform STRING, source STRING, collected_at STRING
) ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t' STORED AS TEXTFILE
LOCATION '${hivevar:silver_path}' TBLPROPERTIES ('external.table.purge'='false');
DESCRIBE FORMATTED posts;
