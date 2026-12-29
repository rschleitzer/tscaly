import { Circle } from "./shapes/circle";
import { Shape } from "./shapes/shape";
import { Square } from "./shapes/square";

const shapes: Shape[] = [new Circle(1), new Square("2")];
const total: number = shapes.map(s => s.area()).reduce((a, b) => a + b, 0);
console.log(total.toFixed(2));
