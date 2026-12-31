import { useMediaQuery } from "@astryxdesign/core/hooks";
import { Icon } from "@astryxdesign/core/Icon";
import {
  Controls,
  Handle,
  Position,
  ReactFlow,
  ReactFlowProvider,
  useReactFlow,
  useViewportStore,
  type Edge,
  type EdgeProps,
  type Node,
  type NodeProps,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { useEffect, type CSSProperties, type FocusEvent } from "react";

import {
  COLUMNS,
  columnX,
  FULL_WIDTH,
  HEADINGS_AT,
  HEIGHT,
  lineId,
  LINES,
  place,
  route,
  WIDTH,
} from "./layout";
import { mapLabels } from "../components/mapLabels";
import { useLanguage } from "../language/Language";
import type { Texts } from "../language/en";
import { service, SERVICES, type ToolId } from "./services";
import { stepTexts } from "./stories";
import { LESS_MOTION } from "../components/useSteps";
import type { Playing } from "./useStory";

/** Beside the tools of the current step, and of the steps before it. */
type State = "active" | "reached" | "faded" | undefined;
type ToolNode = Node<
  {
    tool: ToolId;
    note: string;
    state: State;
    isChosen: boolean;
    onChoose: () => void;
    /** Where the name starts in the agent, which is wider than a small screen. */
    nameAt: number;
  },
  "tool"
>;
type HeadingNode = Node<{ name: (typeof COLUMNS)[number] }, "heading">;
type LineEdge = Edge<
  { path: string; state: State; isAgent: boolean; pulse: string | null; isLooping: boolean },
  "line"
>;

/** From this width the whole map can be read. A smaller one follows the story instead. */
const WIDE = 1100;

function Tool({ data }: NodeProps<ToolNode>) {
  const { tool, note, state, isChosen, onChoose, nameAt } = data;
  const { texts } = useLanguage();
  const { getZoom, setCenter } = useReactFlow();
  // Someone who walks through the tools with the keyboard always sees the current one.
  const show = (event: FocusEvent) => {
    if (!event.target.matches(":focus-visible")) return;
    const { x, y } = place(tool);
    void setCenter(x + (tool === "agent" ? nameAt : 0) + WIDTH / 2, y + HEIGHT / 2, { zoom: getZoom() });
  };
  const isWide = useViewportStore(({ width }) => width >= WIDE);
  return (
    <>
      <button
        type="button"
        className="company-tool nodrag"
        data-tool={tool}
        data-state={state}
        aria-pressed={isChosen}
        onClick={onChoose}
        {...(!isWide && { onFocus: show })}
        {...(!isWide &&
          tool === "agent" && { style: { justifyContent: "left", paddingLeft: nameAt } })}
      >
        <Icon icon={SERVICES[tool].icon} />
        <span>
          <strong>{service(tool, texts).name}</strong>
          {/* The key lets a new note arrive. */}
          <span key={note} className="company-note">
            {note}
          </span>
        </span>
      </button>
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
    </>
  );
}

function Heading({ data }: NodeProps<HeadingNode>) {
  return <p className="company-heading">{useLanguage().texts.company.columns[data.name]}</p>;
}

function Line({ data }: EdgeProps<LineEdge>) {
  if (!data) return null;
  return (
    <g className="company-line" data-state={data.state} data-agent={data.isAgent || undefined}>
      <path d={data.path} />
      {data.pulse && (
        <path
          className="company-pulse"
          d={data.pulse}
          pathLength={100}
          data-looping={data.isLooping || undefined}
        />
      )}
    </g>
  );
}

const NODE_TYPES = { tool: Tool, heading: Heading };
const EDGE_TYPES = { line: Line };

const HEADINGS: HeadingNode[] = COLUMNS.map((name, column) => ({
  id: name,
  type: "heading",
  position: { x: columnX(column), y: HEADINGS_AT },
  data: { name },
}));

interface Props {
  playing: Playing;
  chosen: ToolId | null;
  onChoose: (tool: ToolId | null) => void;
}

function draw({ playing, chosen, onChoose }: Props, texts: Texts): {
  nodes: (ToolNode | HeadingNode)[];
  edges: LineEdge[];
} {
  const { story, index, step, isPlaying } = playing;
  const past = story.steps.slice(0, index + 1);
  const reached = new Set(past.flatMap(({ from, to }) => [from, to]));
  const travelled = new Set(past.map(({ from, to }) => lineId(from, to)));
  const beside = new Set(
    LINES.filter(({ ends }) => chosen && ends.includes(chosen)).flatMap(({ ends }) => ends),
  );
  const toolState = (tool: ToolId): State => {
    if (chosen) return tool === chosen ? "active" : beside.has(tool) ? "reached" : "faded";
    if (tool === step.from || tool === step.to) return "active";
    return reached.has(tool) ? "reached" : undefined;
  };
  const noteOf = (tool: ToolId) => {
    const last = past.findLast(({ to }) => to === tool);
    return last ? stepTexts(story, last, texts).mark : service(tool, texts).role;
  };
  const nodes = (Object.keys(SERVICES) as ToolId[]).map<ToolNode>((tool) => ({
    id: tool,
    type: "tool",
    // Without it React Flow hides every tool to measure it again at each step.
    measured: { width: tool === "agent" ? FULL_WIDTH : WIDTH, height: HEIGHT },
    position: place(tool),
    data: {
      tool,
      note: noteOf(tool),
      state: toolState(tool),
      isChosen: tool === chosen,
      onChoose: () => onChoose(tool === chosen ? null : tool),
      nameAt: place(cameraTool(playing, chosen)).x + 14,
    },
  }));
  const edges = LINES.map<LineEdge>(({ id, ends }) => {
    const isActive = !chosen && id === lineId(step.from, step.to);
    const isOfChosen = chosen !== null && ends.includes(chosen);
    const state: State = chosen
      ? isOfChosen
        ? "active"
        : "faded"
      : isActive
        ? "active"
        : travelled.has(id)
          ? "reached"
          : undefined;
    return {
      id,
      type: "line",
      source: ends[0],
      target: ends[1],
      ariaLabel: texts.common.drawing.line(
        service(ends[0], texts).name,
        service(ends[1], texts).name,
      ),
      zIndex: state === "active" ? 1 : 0,
      data: {
        path: route(...ends),
        state,
        isAgent: ends.includes("agent"),
        pulse: isActive ? route(step.from, step.to) : null,
        isLooping: isPlaying,
      },
    };
  });
  return { nodes: [...HEADINGS, ...nodes], edges };
}

/** The tool where the story is. For the agent, which is as wide as the map, the one it talks to. */
function cameraTool({ step }: Playing, chosen: ToolId | null): ToolId {
  if (chosen) return chosen === "agent" ? "allure" : chosen;
  return step.to === "agent" ? step.from : step.to;
}

/** Shows the whole map, or on a small screen the tool where the story is. */
function useCamera({ playing, chosen }: Props) {
  const { setViewport, setCenter } = useReactFlow();
  const width = useViewportStore((state) => state.width);
  const height = useViewportStore((state) => state.height);
  const isStill = useMediaQuery(LESS_MOTION);
  const { from, to } = playing.step;
  const isAgent = chosen ? chosen === "agent" : from === "agent" || to === "agent";
  const tool = cameraTool(playing, chosen);
  useEffect(() => {
    if (!width || !height) return;
    const duration = isStill ? 0 : 600;
    const bottom = place("agent").y + HEIGHT;
    if (width >= WIDE) {
      const tall = bottom - HEADINGS_AT;
      const zoom = Math.min((width - 32) / FULL_WIDTH, (height - 24) / tall);
      const middle = height / 2 - (HEADINGS_AT + tall / 2) * zoom;
      void setViewport({ x: (width - FULL_WIDTH * zoom) / 2, y: middle, zoom }, { duration });
      return;
    }
    const { x, y } = place(tool);
    const zoom = isAgent ? 0.72 : 0.9;
    void setCenter(x + WIDTH / 2, isAgent ? (y + bottom) / 2 : y + HEIGHT / 2, { zoom, duration });
  }, [setViewport, setCenter, width, height, isStill, tool, isAgent]);
}

function Drawing(props: Props) {
  const { texts } = useLanguage();
  const { nodes, edges } = draw(props, texts);
  useCamera(props);
  const isWide = useViewportStore(({ width }) => width >= WIDE);
  return (
    <ReactFlow
      nodes={nodes}
      edges={edges}
      nodeTypes={NODE_TYPES}
      edgeTypes={EDGE_TYPES}
      ariaLabelConfig={mapLabels(texts)}
      minZoom={0.3}
      maxZoom={1.5}
      nodesDraggable={false}
      nodesConnectable={false}
      nodesFocusable={false}
      edgesFocusable={false}
      elementsSelectable={false}
      deleteKeyCode={null}
      zoomOnScroll={false}
      zoomOnDoubleClick={false}
      preventScrolling={false}
      attributionPosition="top-right"
      onPaneClick={() => props.onChoose(null)}
    >
      {!isWide && <Controls showInteractive={false} />}
    </ReactFlow>
  );
}

/** All the tools of the company, and the way of the story between them. */
export function CompanyMap(props: Props) {
  return (
    // Its lines run from left to right in every language.
    <div dir="ltr" className="company-map" style={{ "--full-width": `${FULL_WIDTH}px` } as CSSProperties}>
      <ReactFlowProvider>
        <Drawing {...props} />
      </ReactFlowProvider>
    </div>
  );
}
