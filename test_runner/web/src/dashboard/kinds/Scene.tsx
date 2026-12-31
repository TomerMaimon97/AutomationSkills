import type { ReactNode } from "react";

import type { Texts } from "../../language/en";

export type KindId = keyof Texts["dashboard"]["project"]["kinds"];

const CHECK = "M-4 0l3 3 5-6";

/** What one kind of test does, as a small drawing that plays once each time it is made. */
const SCENES: Record<KindId, ReactNode> = {
  // A cursor presses a button, and the page answers.
  ui: (
    <>
      <rect className="scene-box" x="70" y="10" width="180" height="80" rx="6" />
      <path className="scene-line" d="M70 26h180" />
      <rect className="scene-fill" x="86" y="38" width="62" height="38" rx="3" />
      <rect className="scene-press" x="164" y="54" width="70" height="22" rx="4" />
      <path className="scene-check scene-late" d={CHECK} transform="translate(199 65)" />
      <path className="scene-cursor" d="M0 0l5 15 3-6 6-3z" />
    </>
  ),
  // A question goes to the server, and its answer comes back.
  api: (
    <>
      <rect className="scene-box" x="20" y="28" width="70" height="44" rx="6" />
      <rect className="scene-box" x="230" y="28" width="70" height="44" rx="6" />
      <path className="scene-line" d="M242 42h46M242 50h46M242 58h28M32 50h30" />
      <path className="scene-line" d="M96 42h128M96 60h128" strokeDasharray="3 5" />
      <circle className="scene-dot scene-ask" cx="96" cy="42" r="6" />
      <circle className="scene-good scene-answer" cx="224" cy="60" r="6" />
    </>
  ),
  // One customer walks the whole way through the shop.
  e2e: (
    <>
      <path className="scene-line" d="M30 50h260" />
      <path className="scene-way" d="M30 50h260" pathLength={1} />
      {[30, 95, 160, 225, 290].map((x, number) => (
        <g key={x} className="scene-stop" style={{ animationDelay: `${number * 300}ms` }}>
          <circle className="scene-good" cx={x} cy="50" r="12" />
          <path className="scene-tick" d={CHECK} transform={`translate(${x} 50)`} />
        </g>
      ))}
    </>
  ),
  // The keyboard reaches each part of the page.
  accessibility: (
    <>
      <rect className="scene-fill" x="40" y="22" width="64" height="24" rx="4" />
      <rect className="scene-fill" x="128" y="22" width="64" height="24" rx="4" />
      <rect className="scene-fill" x="216" y="22" width="64" height="24" rx="4" />
      <path className="scene-line" d="M40 64h240M40 76h170" />
      <rect className="scene-ring" x="212" y="18" width="72" height="32" rx="7" />
    </>
  ),
  // What comes from outside bounces off.
  security: (
    <>
      <path className="scene-shield" d="M160 10l34 12v24c0 22-14 36-34 44-20-8-34-22-34-44V22z" />
      <path className="scene-check" d={CHECK} transform="translate(160 48) scale(2)" />
      <g className="scene-attack">
        <path d="M-6-6L6 6M6-6L-6 6" transform="translate(84 48)" />
      </g>
      <g className="scene-attack scene-second">
        <path d="M-6-6L6 6M6-6L-6 6" transform="translate(236 48)" />
      </g>
    </>
  ),
  // More and more visitors come at once.
  load: (
    <>
      <path className="scene-line" d="M20 90h280" />
      {[14, 20, 27, 34, 42, 50, 58, 65, 71, 76].map((height, number) => (
        <rect
          key={height}
          className="scene-visitors"
          x={26 + number * 27}
          y={90 - height}
          width="18"
          height={height}
          rx="2"
          style={{ animationDelay: `${number * 90}ms` }}
        />
      ))}
    </>
  ),
};

export function Scene({ of }: { of: KindId }) {
  return (
    <svg className="scene" viewBox="0 0 320 100" aria-hidden="true">
      {SCENES[of]}
    </svg>
  );
}
