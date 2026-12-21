#!/bin/bash
set -eu
airflow db migrate >/tmp/setup.log
run_shift() {
  airflow dags test regional_shift "$1" >/tmp/shift.log 2>&1 || { tail -25 /tmp/shift.log; return 1; }
}
run_shift 2026-03-01
test "$(cat /tmp/publication.json)" = '[250, 250, 250, 0]'
echo "False green reproduced"
export ENFORCE=1
if airflow dags test regional_shift 2026-03-02 >/tmp/shift.log 2>&1; then echo "Gate accepted incomplete delivery"; exit 1; fi
grep -q 'Regional volume gate blocked publication' /tmp/shift.log
export REDELIVER=1
run_shift 2026-03-03
test "$(cat /tmp/publication.json)" = '[250, 250, 250, 250]'
echo "Recovery verified"
