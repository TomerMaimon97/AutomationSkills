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

type MapNode = Node<{ name: string; note: string; href: string; kind: "site" | "page" }, "box">;

// The size of a node is also in app.css.
const WIDTH = 272;
const HEIGHT = 72;
// Without it React Flow hides every node to measure it again whenever one is pointed at.
const MEASURED = { width: WIDTH, height: HEIGHT };
const ROW = HEIGHT + 12;
const PAGES_AT = WIDTH + 64;
const NEXT_COLUMN = PAGES_AT + WIDTH + 64;
const SITE_GAP = 32;
const PHONE = "(max-width: 40rem)";

function note(cases: number, automated: number, bugs: number, { counts, shell }: Texts): string {
  const parts = [
    counts.cases(cases),
    cases ? shell.mapPage.automated(Math.round((100 * automated) / cases)) : "",
    bugs ? counts.bugs(bugs) : "",
  ];
  return parts.filter(Boolean).join(", ");
}

/** Each site with its pages beside it, in columns as tall as the largest site, or one on a phone. */
function draw(
  pages: PageSummary[],
  isStacked: boolean,
  texts: Texts,
): { nodes: MapNode[]; edges: Edge[] } {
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
      position: { x: left, y: top + ((own.length - 1) * ROW) / 2 },
      data: {
        name: nameOf(site),
        note: note(sum("cases"), sum("automated"), sum("open_bugs"), texts),
        href: `/?${new URLSearchParams({ site })}`,
        kind: "site",
      },
    });
    own.forEach((page, index) => {
      const id = `${site}/${page.page}`;
      nodes.push({
        id,
        type: "box",
        measured: MEASURED,
        position: { x: left + PAGES_AT, y: top + index * ROW },
        data: {
          name: words(page.page),
          note: note(page.cases, page.automated, page.open_bugs, texts),
          href: `/cases?${new URLSearchParams({ site, page_name: page.page })}`,
          kind: "page",
        },
      });
      const ariaLabel = texts.common.drawing.line(nameOf(site), words(page.page));
      edges.push({ id, source: site, target: id, ariaLabel });
    });
    top += own.length * ROW + SITE_GAP;
  }
  return { nodes, edges };
}

function Box({ data, positionAbsoluteX: x, positionAbsoluteY: y }: NodeProps<MapNode>) {
  const { getZoom, setCenter } = useReactFlow();
  // Someone who walks through the links with the keyboard always sees the current one.
  const show = (event: FocusEvent) => {
    if (event.target.matches(":focus-visible"))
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
      <Handle type="source" position={Position.Right} />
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
  const { nodes, edges } = draw(pages ?? [], isPhone, texts);
  const [pointed, setPointed] = useState<string | null>(null);
  // A page lies beside its site: "toolshop/home" is a page of "toolshop".
  const isBeside = (id: string) =>
    id === pointed || id.startsWith(`${pointed}/`) || Boolean(pointed?.startsWith(`${id}/`));
  const classOf = (id: string) => (pointed ? (isBeside(id) ? "map-near" : "map-far") : "");
  const first = nodes[0]?.id;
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
          className="map"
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
            fitViewOptions={{
              maxZoom: 1,
              // A phone starts at the first site, because all of them would be too small to read.
              ...(isPhone && {
                nodes: nodes.filter(({ id }) => id === first || id.startsWith(`${first}/`)),
              }),
            }}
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
            <Controls showInteractive={false} />
          </ReactFlow>
        </div>
      )}
    </VStack>
  );
}
