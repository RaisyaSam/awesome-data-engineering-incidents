#!/bin/bash
set -euo pipefail
bin=/opt/kafka/bin
server=localhost:9092
topic=de005
/etc/kafka/docker/run > /tmp/broker.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in {1..60}; do
  if ! kill -0 "$pid"; then tail /tmp/broker.log; exit 1; fi
  if (echo > /dev/tcp/localhost/9092) 2>/dev/null; then break; fi
  sleep 1
done
"$bin/kafka-topics.sh" --bootstrap-server "$server" --create --topic "$topic" --partitions 1 --replication-factor 1
printf '%s\n' '81:1,put,12' '81:3,delete,0' '82:1,put,6' '81:2,put,8' > /tmp/sent
"$bin/kafka-console-producer.sh" --bootstrap-server "$server" --topic "$topic" --property parse.key=true --property key.separator=: < /tmp/sent
"$bin/kafka-console-consumer.sh" --bootstrap-server "$server" --topic "$topic" --from-beginning --timeout-ms 20000 --max-messages 4 --property print.key=true --property key.separator=: >/tmp/seen
diff /tmp/sent /tmp/seen
awk -F '[:,]' '{last[$1]=$3; if($2>rev[$1]){rev[$1]=$2; state[$1]=$3}} END{print "arrival",last[81],"revision",state[81]; if(last[81]!="put" || state[81]!="delete" || state[82]!="put")exit 1}' /tmp/seen
