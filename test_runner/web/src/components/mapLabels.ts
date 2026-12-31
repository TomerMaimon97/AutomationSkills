import type { Texts } from "../language/en";

/** The names of the buttons of React Flow, which has only English ones, for screen readers. */
export function mapLabels({ common }: Texts) {
  const { controls, zoomIn, zoomOut, showAll } = common.drawing;
  return {
    "controls.ariaLabel": controls,
    "controls.zoomIn.ariaLabel": zoomIn,
    "controls.zoomOut.ariaLabel": zoomOut,
    "controls.fitView.ariaLabel": showAll,
  };
}
