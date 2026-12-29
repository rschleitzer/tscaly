import { Shape, Square } from "./shapes";

const shapes: Shape[] = [new Square(2), new Square(3)];
let total = 0;
for (const shape of shapes) total += shape.area();
console.log(shapes.length, "shapes,", total, "square metres");
