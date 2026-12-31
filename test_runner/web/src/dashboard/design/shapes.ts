import type { Texts } from "../../language/en";

export type PrincipleId = keyof Texts["dashboard"]["code"]["principles"];

/** The drawing is this many units wide and high, and each box this large. */
export const CANVAS = { width: 420, height: 320 } as const;
export const BOX = { width: 118, height: 40 } as const;

export interface Box {
  /** The name of a real class, or of what it works with. */
  name: string;
  x: number;
  y: number;
  /** The class that the principle is about. */
  isMain?: true;
  /** Something from outside this project, or only a promise of what is there. */
  isOutside?: true;
}

export interface Shape {
  /** The boxes keep their order, so that each moves to its next place. */
  boxes: readonly Box[];
  /** From one box to another, by their numbers. */
  lines: readonly (readonly [number, number])[];
  /** A class that holds other boxes. */
  frame?: { x: number; y: number; width: number; height: number; name: string };
}

const LEFT = 16;
const MIDDLE = 151;
const RIGHT = 286;

/** What each principle looks like in this project. */
export const SHAPES: Record<PrincipleId, Shape> = {
  inheritance: {
    boxes: [
      { name: "BasePage", x: MIDDLE, y: 30, isMain: true },
      { name: "RecordPage", x: 60, y: 140 },
      { name: "DashboardPage", x: 242, y: 140 },
      { name: "CasePage", x: LEFT, y: 250 },
      { name: "BugPage", x: MIDDLE, y: 250 },
    ],
    lines: [
      [0, 1],
      [0, 2],
      [1, 3],
      [1, 4],
    ],
  },
  encapsulation: {
    frame: { x: 202, y: 40, width: 208, height: 240, name: "LoginPage" },
    boxes: [
      { name: "sign_in()", x: 148, y: 140, isMain: true },
      { name: "username", x: 280, y: 88 },
      { name: "password", x: 280, y: 148 },
      { name: "submit", x: 280, y: 208 },
      { name: "test", x: 12, y: 140 },
    ],
    lines: [[4, 0]],
  },
  composition: {
    frame: { x: 72, y: 64, width: 276, height: 150, name: "CheckoutPage" },
    boxes: [
      { name: "CartStep", x: 90, y: 110 },
      { name: "SignInStep", x: 212, y: 110 },
      { name: "AddressStep", x: 90, y: 154 },
      { name: "PaymentStep", x: 212, y: 154 },
    ],
    lines: [],
  },
  abstraction: {
    boxes: [
      { name: "Verify", x: MIDDLE, y: 40 },
      { name: "Response", x: MIDDLE, y: 140, isMain: true },
      { name: "Playwright", x: 60, y: 240, isOutside: true },
      { name: "test server", x: 242, y: 240, isOutside: true },
    ],
    lines: [
      [0, 1],
      [1, 2],
      [1, 3],
    ],
  },
  responsibility: {
    boxes: [
      { name: "ApiClient", x: LEFT, y: 80 },
      { name: "AxeScanner", x: MIDDLE, y: 80 },
      { name: "BrowserPage", x: RIGHT, y: 80 },
      { name: "Element", x: LEFT, y: 200 },
      { name: "LoadRunner", x: MIDDLE, y: 200 },
      { name: "PandasTable", x: RIGHT, y: 200 },
    ],
    lines: [],
  },
  factory: {
    boxes: [
      { name: "Verify", x: LEFT, y: 140, isMain: true },
      { name: "element()", x: 270, y: 35 },
      { name: "page()", x: 270, y: 105 },
      { name: "response()", x: 270, y: 175 },
      { name: "value()", x: 270, y: 245 },
    ],
    lines: [
      [0, 1],
      [0, 2],
      [0, 3],
      [0, 4],
    ],
  },
  facade: {
    boxes: [
      { name: "test", x: MIDDLE, y: 30 },
      { name: "toolshop", x: MIDDLE, y: 130, isMain: true },
      { name: "ui", x: LEFT, y: 240 },
      { name: "api", x: MIDDLE, y: 240 },
      { name: "carts", x: RIGHT, y: 240 },
    ],
    lines: [
      [0, 1],
      [1, 2],
      [1, 3],
      [1, 4],
    ],
  },
  adapter: {
    boxes: [
      { name: "test", x: LEFT, y: 140 },
      { name: "BrowserPage", x: MIDDLE, y: 80, isMain: true },
      { name: "LoadRunner", x: MIDDLE, y: 200, isMain: true },
      { name: "Playwright", x: RIGHT, y: 80, isOutside: true },
      { name: "Locust", x: RIGHT, y: 200, isOutside: true },
    ],
    lines: [
      [0, 1],
      [0, 2],
      [1, 3],
      [2, 4],
    ],
  },
};
