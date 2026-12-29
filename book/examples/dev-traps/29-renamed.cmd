sed 's/Node/Knot/g' node.scaly > knot.scaly; scaly build knot.scaly -o knot.bin && ./knot.bin
