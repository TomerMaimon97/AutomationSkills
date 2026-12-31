import type { CSSProperties } from "react";

import { BOX, CANVAS, SHAPES, type Box, type PrincipleId } from "./shapes";

/** The most boxes that one drawing needs. The others wait unseen in the middle. */
const BOXES = 6;
const HIDDEN: Box = {
  name: "",
  x: (CANVAS.width - BOX.width) / 2,
  y: (CANVAS.height - BOX.height) / 2,
};

const middle = ({ x, y }: Box) => ({ x: x + BOX.width / 2, y: y + BOX.height / 2 });

/** One principle as boxes. The same boxes move to their new places when it changes. */
export function Drawing({ of }: { of: PrincipleId }) {
  const { boxes, lines, frame } = SHAPES[of];
  return (
    <svg
      className="drawing"
      viewBox={`0 0 ${CANVAS.width} ${CANVAS.height}`}
      direction="ltr"
      aria-hidden="true"
    >
      {/* The key draws new lines and a new frame, while the boxes stay. */}
      <g key={of} className="drawing-new">
        {frame && (
          <>
            <rect
              className="drawing-frame"
              x={frame.x}
              y={frame.y}
              width={frame.width}
              height={frame.height}
              rx={10}
            />
            <text className="drawing-title" x={frame.x + 14} y={frame.y + 27}>
              {frame.name}
            </text>
          </>
        )}
        {lines.map(([from, to]) => {
          const start = middle(boxes[from] ?? HIDDEN);
          const end = middle(boxes[to] ?? HIDDEN);
          return (
            <path
              key={`${from} ${to}`}
              className="drawing-line"
              pathLength={1}
              d={`M${start.x} ${start.y}L${end.x} ${end.y}`}
            />
          );
        })}
      </g>
      {Array.from({ length: BOXES }, (_, number) => {
        const box = boxes[number];
        const { x, y, name, isMain, isOutside } = box ?? HIDDEN;
        return (
          <g
            key={number}
            className="drawing-box"
            data-main={isMain}
            data-outside={isOutside}
            data-hidden={!box || undefined}
            style={{ "--x": `${x}px`, "--y": `${y}px` } as CSSProperties}
          >
            <rect width={BOX.width} height={BOX.height} rx={6} />
            <text x={BOX.width / 2} y={BOX.height / 2}>
              {name}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
