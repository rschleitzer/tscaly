sed -n '/procedure visit(mutable this/,/"transformer-tag"/p' ../../../packages/tscaly/0.2.0/tscaly/emitter.scaly | grep -oE 'this\.visit_[a-z_]+' | sed 's/this\.//'
