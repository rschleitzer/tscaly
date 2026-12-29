TSCALY_PROGRESS=1 tscaly_exec --bench-batch hello.scenario | grep -c '^check' || true
