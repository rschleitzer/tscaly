grep -ohE '^[^;]*\.stop\("[a-z0-9-]+"' ../../../packages/tsdriver/0.1.0/tsdriver/*.scaly | grep -oE '"[a-z0-9-]+"' | sort -u | tr -d '"'
