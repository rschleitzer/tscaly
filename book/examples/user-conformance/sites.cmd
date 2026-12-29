grep -v '^#' ../../../packages/tscaly/tests/errorsites-accepted.txt | grep . | cut -f 4 | cut -d ' ' -f 1 | sort | uniq -c | sed 's/^ *//'
