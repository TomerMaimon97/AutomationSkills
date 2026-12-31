import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Skeleton } from "@astryxdesign/core/Skeleton";
import { Text } from "@astryxdesign/core/Text";
import { VStack } from "@astryxdesign/core/VStack";
import {
  Controls,
  Handle,
  Position,
  ReactFlow,
  useReactFlow,
  type Edge,
  type Node,
  type NodeProps,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { useState, type FocusEvent } from "react";

import type { PageSummary } from "../api/client";
import { useSite } from "../api/site";
import { useLoaded } from "../api/useLoaded";
import { mapLabels } from "../components/mapLabels";
import { Problem } from "../components/Problem";
import { nameOf, SITES, words } from "../kinds/kind";
import { useLanguage } from "../language/Language";
import type { Texts } from "../language/en";

interface MapBox {
  name: string;
  note: string;
  href: string;
  kind: "site" | "page";
  /** On a phone, where the pages of a site stand below it. */
  isStacked: boolean;
  [key: string]: unknown;
}
type MapNode = Node<MapBox, "box">;

// The size of a node is also in app.css.
const WIDTH = 272;
const HEIGHT = 72;
// Without it React Flow hides every node to measure it again whenever one is pointed at.
const MEASURED = { width: WIDTH, height: HEIGHT };
const ROW = HEIGHT + 12;
const PAGES_AT = WIDTH + 64;
const NEXT_COLUMN = PAGES_AT + WIDTH + 64;
const SITE_GAP = 32;
/** How far a page stands from the edge when it is below its site. */
const INDENT = 32;
/** Also a phone on its side, which is wide but too low for a drawing to move around in. */
const PHONE = "(max-width: 40rem), (max-height: 30rem) and (max-width: 64rem)";

function note(cases: number, automated: number, bugs: number, { counts, shell }: Texts): string {
  const parts = [
    counts.cases(cases),
    cases ? shell.mapPage.automated(Math.round((100 * automated) / cases)) : "",
    bugs ? counts.bugs(bugs) : "",
  ];
  return parts.filter(Boolean).join(", ");
}

/** Each site with its pages beside it, in columns as tall as the largest site, or below it on a phone. */
function draw(
  pages: PageSummary[],
  isStacked: boolean,
  texts: Texts,
): { nodes: MapNode[]; edges: Edge[]; height: number } {
  const nodes: MapNode[] = [];
  const edges: Edge[] = [];
  const rows = SITES.map((site) => pages.filter((page) => page.site === site).length);
  const tallest = isStacked ? Infinity : Math.max(...rows) * ROW;
  let [left, top] = [0, 0];
  for (const site of SITES) {
    const own = pages
      .filter((page) => page.site === site)
      .sort((one, other) => other.cases - one.cases);
    if (own.length === 0) continue;
    if (top > 0 && top + own.length * ROW > tallest) {
      left += NEXT_COLUMN;
      top = 0;
    }
    const sum = (field: "cases" | "automated" | "open_bugs") =>
      own.reduce((total, page) => total + page[field], 0);
    nodes.push({
      id: site,
      type: "box",
      measured: MEASURED,
      position: { x: left, y: isStacked ? top : top + ((own.length - 1) * ROW) / 2 },
      data: {
        name: nameOf(site),
        note: note(sum("cases"), sum("automated"), sum("open_bugs"), texts),
        href: `/?${new URLSearchParams({ site })}`,
        kind: "site",
        isStacked,
      },
    });
    if (isStacked) top += ROW;
    own.forEach((page, index) => {
      const id = `${site}/${page.page}`;
      nodes.push({
        id,
        type: "box",
        measured: MEASURED,
        position: { x: left + (isStacked ? INDENT : PAGES_AT), y: top + index * ROW },
        data: {
          name: words(page.page),
          note: note(page.cases, page.automated, page.open_bugs, texts),
          href: `/cases?${new URLSearchParams({ site, page_name: page.page })}`,
          kind: "page",
          isStacked,
        },
      });
      const ariaLabel = texts.common.drawing.line(nameOf(site), words(page.page));
      edges.push({
        id,
        source: site,
        target: id,
        ariaLabel,
        ...(isStacked && { type: "smoothstep" }),
      });
    });
    top += own.length * ROW + SITE_GAP;
  }
  return { nodes, edges, height: top };
}

function Box({ data, positionAbsoluteX: x, positionAbsoluteY: y }: NodeProps<MapNode>) {
  const { getZoom, setCenter } = useReactFlow();
  // Someone who walks through the links with the keyboard always sees the current one. On a phone
  // the page itself scrolls there.
  const show = (event: FocusEvent) => {
    if (!data.isStacked && event.target.matches(":focus-visible"))
      void setCenter(x + WIDTH / 2, y + HEIGHT / 2, { zoom: getZoom() });
  };
  return (
    <div className="map-node" data-kind={data.kind} onFocus={show}>
      <Link color="primary" weight="medium" href={data.href} draggable={false}>
        {data.name}
      </Link>
      <Text as="div" size="sm" color="secondary" maxLines={1}>
        {data.note}
      </Text>
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={data.isStacked ? Position.Bottom : Position.Right} />
    </div>
  );
}

const NODE_TYPES = { box: Box };

/** The tested sites and their pages, as a drawing to move around in. */
export function MapPage() {
  const { site } = useSite();
  const { texts } = useLanguage();
  const { map, mapPage } = texts.shell;
  const { data, error, reload } = useLoaded<PageSummary[]>("/api/dashboard");
  const isPhone = window.matchMedia(PHONE).matches;
  const pages = data?.filter((page) => !site || page.site === site);
  const { nodes, edges, height } = draw(pages ?? [], isPhone, texts);
  const [pointed, setPointed] = useState<string | null>(null);
  // A page lies beside its site: "toolshop/home" is a page of "toolshop".
  const isBeside = (id: string) =>
    id === pointed || id.startsWith(`${pointed}/`) || Boolean(pointed?.startsWith(`${id}/`));
  const classOf = (id: string) => (pointed ? (isBeside(id) ? "map-near" : "map-far") : "");
  return (
    <VStack gap={6}>
      <VStack gap={1}>
        <Heading level={1}>{map}</Heading>
        <Text color="secondary">{mapPage.intro}</Text>
      </VStack>
      {error && (
        <Problem
          title={mapPage.notLoaded}
          error={error}
          action={{ label: texts.actions.tryAgain, onClick: reload }}
        />
      )}
      {!error && !pages && <Skeleton height={480} />}
      {!error && pages?.length === 0 && (
        <Text color="secondary">{texts.common.noCasesOnSite}</Text>
      )}
      {!error && nodes.length > 0 && (
        <div
          className={isPhone ? "map stacked" : "map"}
          style={isPhone ? { height } : undefined}
          // Its lines run from left to right in every language.
          dir="ltr"
          onFocus={({ target }) =>
            setPointed(target.closest(".react-flow__node")?.getAttribute("data-id") ?? null)
          }
          onBlur={() => setPointed(null)}
        >
          {/* The key fits the drawing to the window again for another site. */}
          <ReactFlow
            key={site}
            nodes={nodes.map((node) => ({ ...node, className: classOf(node.id) }))}
            edges={edges.map((edge) => ({
              ...edge,
              // The line of a page has the ID of the page.
              className: classOf(edge.id),
            }))}
            onNodeMouseEnter={(_, node) => setPointed(node.id)}
            onNodeMouseLeave={() => setPointed(null)}
            nodeTypes={NODE_TYPES}
            ariaLabelConfig={mapLabels(texts)}
            fitView
            fitViewOptions={{ maxZoom: 1, ...(isPhone && { padding: 0.01 }) }}
            // On a phone everything is there, one below the other, so a finger scrolls the page.
            panOnDrag={!isPhone}
            zoomOnPinch={!isPhone}
            zoomOnDoubleClick={!isPhone}
            minZoom={0.2}
            nodesDraggable={false}
            nodesConnectable={false}
            nodesFocusable={false}
            edgesFocusable={false}
            elementsSelectable={false}
            deleteKeyCode={null}
            zoomOnScroll={false}
            preventScrolling={false}
          >
            {!isPhone && <Controls showInteractive={false} />}
          </ReactFlow>
        </div>
      )}
    </VStack>
  );
}
