scaly build node.scaly -o node.bin 2>&1 | sed 's|^.*/scaly/containers/|scaly/containers/|' | grep -c 'List'
