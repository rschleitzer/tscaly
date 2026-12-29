tscaly_exec --bench-batch small.scenario | tr -d '\033' | sed 's/\[[0-9;]*m//g'
