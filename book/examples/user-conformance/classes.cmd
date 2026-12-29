grep -v '^#' ../../../packages/tscaly/tests/accepted.txt | grep . | cut -f 3 | cut -d : -f 1 | sort | uniq -c | sed 's/^ *//'
