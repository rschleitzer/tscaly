TSCALY_CHECKERS=1 TSCALY_PROGRESS=1 tscaly_exec --bench-batch small.scenario | grep '^check ' | sed 's|/.*/project/||'
