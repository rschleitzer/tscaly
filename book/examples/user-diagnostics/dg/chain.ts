interface Wheel { size: number; }
interface Car { wheels: { front: Wheel; rear: Wheel }; }

const parts = { wheels: { front: { size: 16 }, rear: { size: "17" } } };
const car: Car = parts;

type Handler = (event: { id: number }) => void;
const handler: Handler = (event: { id: string }) => {};
