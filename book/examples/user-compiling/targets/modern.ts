export class Counter {
    static made = 0;
    #count = 0;
    step?: number;
    increment(): number {
        this.step ??= 1;
        this.#count += this.step;
        return this.#count ** 2;
    }
}
export function label(c?: Counter): string {
    try {
        return "step " + (c?.step ?? "none");
    } catch {
        return "";
    }
}
export const both = (a: object, b: object) => ({ ...a, ...b });
