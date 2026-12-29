grep -ohE '^[^;]*(record_unported|\.unported|\.stop)\("[a-z0-9-]+"' ../../../packages/ts*/[0-9]*/ts*/*.scaly | grep -oE '"[a-z0-9-]+"' | sort -u | grep -c .
