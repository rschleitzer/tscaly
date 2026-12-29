/** Something with an area. */
export interface Shape {
    readonly name: string;
    area(): number;
}

export class Square implements Shape {
    readonly name = "square";
    constructor(private side: number) {}
    area(): number {
        return this.side ** 2;
    }
}
