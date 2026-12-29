interface Circle {
    radius: number;
}

function area(circle: Circle): number {
    return Math.PI * circle.radius ** 2;
}

const circles: Circle[] = [{ radius: 1 }, { radius: 2 }];
const total = circles.map(area).reduce((sum, a) => sum + a, 0);
console.log(total.toFixed(2));
