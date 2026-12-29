// small-lib.d.ts -- a file of The tscaly Book, not of the port: the smallest
// default library a check runs with. It declares the global types the
// checker asks for by name, and a console.
interface Array<T> { length: number; [n: number]: T; }
interface Boolean {}
interface CallableFunction {}
interface Function {}
interface IArguments {}
interface NewableFunction {}
interface Number {}
interface Object {}
interface RegExp {}
interface String { length: number; }
declare const console: { log(...data: any[]): void; };
