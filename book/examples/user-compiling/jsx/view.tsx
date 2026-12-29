declare global {
    namespace JSX { interface IntrinsicElements { p: { className?: string }; } }
}
declare const React: any;
export const view = <p className="note">hello</p>;
