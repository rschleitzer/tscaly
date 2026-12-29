#!/bin/sh
# count.sh -- a script of The tscaly Book: how many messages the port's
# table has, and how many of them are of a category other than error.
table=../../../packages/tsbase/0.1.0/tsbase/DiagnosticMessages.scaly
awk '/ function text_of_/ { texts = 1 } / function category_of_/ { texts = 0 }
     texts && /if code =/ { n++ }
     END { print "messages: " n }' $table
awk '/ function category_of_/ { categories = 1 } / function text_of_/ { categories = 0 }
     categories && /return [0-9]/ { n[$2]++ }
     END { print "warning (0): " n[0] + 0; print "suggestion (2): " n[2] + 0
           print "message (3): " n[3] + 0 }' $table
