interface Point { x: number; y: number; }

const origin: Point = { x: 0, y: "0" };

function dist(a: Point, b: Point): number {
    return a.x - b.x;
}
function dist(a: Point): number {
    return a.x;
}
