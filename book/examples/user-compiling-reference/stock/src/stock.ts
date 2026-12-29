const stock = new Map<string, number>([["nails", 400], ["screws", 250]]);

export async function order(item: string, count: number): Promise<string> {
    const left = stock.get(item) - count;
    stock.set(item, left);
    return `${count} ${item} ordered, ${left} left`;
}

export const names = [...stock.keys()].sort().join(", ");
