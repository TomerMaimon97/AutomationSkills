/** Where the owl is: how far from the right corner, and how high above the floor. The styles read both. */
export type Axis = "--walked" | "--height";

/** Where it is at this moment, also halfway through an animation. */
export function placeOf(element: HTMLElement, axis: Axis): number {
  return parseFloat(getComputedStyle(element).getPropertyValue(axis)) || 0;
}

export function put(element: HTMLElement, axis: Axis, pixels: number) {
  element.style.setProperty(axis, `${pixels}px`);
}

/** How far it can go, with the same margin on both sides, and up to the top of the window. */
export function roomOf(element: HTMLElement, axis: Axis): number {
  if (axis === "--height") return Math.max(0, window.innerHeight - element.offsetHeight);
  const floor = element.parentElement?.clientWidth ?? 0;
  const margins = 2 * parseFloat(getComputedStyle(element).right);
  return Math.max(0, floor - element.offsetWidth - margins);
}

/** Puts it as near as the window allows. */
export function putInside(element: HTMLElement, axis: Axis, pixels: number) {
  put(element, axis, Math.min(Math.max(0, pixels), roomOf(element, axis)));
}

/** Stops an animation in place. */
export function halt(element: HTMLElement, axis: Axis, animation: Animation) {
  put(element, axis, placeOf(element, axis));
  animation.cancel();
}
