grep -cE '^[^;]*(record_unported|\.unported|\.stop)\("' ../../../packages/ts*/[0-9]*/ts*/*.scaly | grep -v ':0$'
