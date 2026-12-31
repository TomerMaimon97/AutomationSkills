import type { ToolId } from "./services";
import { STORIES } from "./stories";

// The sizes of a node are also in company.css.
export const WIDTH = 204;
export const HEIGHT = 68;
const GUTTER = 72;
const ROW = HEIGHT + 24;
const ROWS = 4;
const AGENT_AT = ROWS * ROW + 40;
const LANE = 14;
export const HEADINGS_AT = -112;

export const COLUMNS = ["plan", "build", "run", "results", "tell", "release"] as const;
const SIZES = [3, 2, 3, 4, 3, 3];
export const FULL_WIDTH = COLUMNS.length * (WIDTH + GUTTER) - GUTTER + 40;

/** The column and the row of each tool. The agent lies below all of them. */
const PLACES: Record<Exclude<ToolId, "agent">, [column: number, row: number]> = {
  calendar: [0, 0],
  tuskr: [0, 1],
  jira: [0, 2],
  github: [1, 0],
  postman: [1, 1],
  playwright: [2, 0],
  jenkins: [2, 1],
  grafana: [2, 2],
  drive: [3, 0],
  allure: [3, 1],
  testRunner: [3, 2],
  sheets: [3, 3],
  gmail: [4, 0],
  chat: [4, 1],
  slack: [4, 2],
  supabase: [5, 0],
  vercel: [5, 1],
  sentry: [5, 2],
};

export const columnX = (column: number) => column * (WIDTH + GUTTER);

/** The top left corner of a tool. A short column is centred beside the tallest. */
export function place(tool: ToolId): { x: number; y: number } {
  if (tool === "agent") return { x: 0, y: AGENT_AT };
  const [column, row] = PLACES[tool];
  return { x: columnX(column), y: (row + (ROWS - (SIZES[column] ?? ROWS)) / 2) * ROW };
}

export interface Line {
  id: string;
  ends: [ToolId, ToolId];
}

/** The same line for both directions. */
export function lineId(one: ToolId, other: ToolId): string {
  return [one, other].sort().join(" ");
}

/** Every line that a story uses, once. */
export const LINES: Line[] = [
  ...new Map(
    STORIES.flatMap(({ steps }) => steps).map(({ from, to }) => [
      lineId(from, to),
      { id: lineId(from, to), ends: [from, to].sort() as [ToolId, ToolId] },
    ]),
  ).values(),
];

function distance({ ends: [one, other] }: Line): number {
  if (one === "agent" || other === "agent") return 0;
  return Math.abs(PLACES[one][0] - PLACES[other][0]);
}

/** Lines over more than one column go above the tools, the longest on top. */
const LANES = LINES.filter((line) => distance(line) > 1)
  .sort((one, other) => distance(one) - distance(other))
  .map(({ id }) => id);

type Point = [x: number, y: number];

/** Straight lines through the points, with round corners. */
function rounded(points: Point[]): string {
  const parts = points.map(([x, y], index) => {
    const before = points[index - 1];
    const after = points[index + 1];
    if (!before) return `M${x} ${y}`;
    if (!after) return `L${x} ${y}`;
    const near = ([toX, toY]: Point): Point => {
      const length = Math.hypot(toX - x, toY - y);
      const share = Math.min(10, length / 2) / (length || 1);
      return [x + (toX - x) * share, y + (toY - y) * share];
    };
    return `L${near(before).join(" ")}Q${x} ${y} ${near(after).join(" ")}`;
  });
  return parts.join("");
}

/** The way from one tool to another. The way back has the same shape. */
export function route(from: ToolId, to: ToolId): string {
  const middle = (tool: ToolId) => place(tool).y + HEIGHT / 2;
  if (from === "agent" || to === "agent") {
    const tool = from === "agent" ? to : from;
    if (tool === "agent") return "";
    const side = place(tool).x + WIDTH;
    const gutter = side + 12 + PLACES[tool][1] * 7;
    const down: Point[] = [
      [side, middle(tool)],
      [gutter, middle(tool)],
      [gutter, AGENT_AT],
    ];
    return rounded(from === "agent" ? down.reverse() : down);
  }
  const [start, end] = [place(from), place(to)];
  const columns = PLACES[to][0] - PLACES[from][0];
  if (columns === 0) {
    const x = start.x + WIDTH / 2;
    return start.y < end.y ? `M${x} ${start.y + HEIGHT}V${end.y}` : `M${x} ${start.y}V${end.y + HEIGHT}`;
  }
  const isRight = columns > 0;
  const out: Point = [start.x + (isRight ? WIDTH : 0), middle(from)];
  const into: Point = [end.x + (isRight ? 0 : WIDTH), middle(to)];
  if (Math.abs(columns) === 1) {
    const half = (out[0] + into[0]) / 2;
    return `M${out.join(" ")}C${half} ${out[1]} ${half} ${into[1]} ${into.join(" ")}`;
  }
  const lane = LANES.indexOf(lineId(from, to));
  const top = -20 - lane * LANE;
  // Always the right side of the left tool and the left side of the right one, clear of the agent's lines.
  const beside = (x: number, isLeftTool: boolean) => x + (isLeftTool ? 44 : -10) + lane * (isLeftTool ? 5 : -4);
  const [outX, intoX] = [beside(out[0], isRight), beside(into[0], !isRight)];
  return rounded([out, [outX, out[1]], [outX, top], [intoX, top], [intoX, into[1]], into]);
}
