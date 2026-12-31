import { Hammer, MousePointer2, Search, Shovel, Wrench } from "lucide-react";

import { Owl } from "../../detective/Owl";
import { QUERY, type LiveStep, type Products } from "./steps";

const SHOWN = {
  loading: ["empty", "empty", "empty"],
  matching: ["pliers", "pliers", "pliers"],
  mixed: ["hammer", "wrench", "shovel"],
} as const satisfies Record<Products, readonly string[]>;

type Tool = (typeof SHOWN)[Products][number];

/** A small shop that shows one step of the test. The steps beside it say the same in words. */
export function Shop({ step }: { step: LiveStep }) {
  return (
    <div className="shop" data-step={step.id} dir="ltr" aria-hidden="true">
      <div className="shop-bar">
        <span />
        <span />
        <span />
      </div>
      <div className="shop-search">
        <Search size={16} />
        <span className="shop-query">{QUERY}</span>
      </div>
      {/* The key lets each list arrive as a new one. */}
      <div key={step.products} className="shop-products">
        {SHOWN[step.products].map((tool, index) => (
          <div key={index} className="shop-product" data-tool={tool}>
            <Drawing tool={tool} />
            <span className="shop-name" />
            <span className="shop-price" />
          </div>
        ))}
      </div>
      <MousePointer2 className="shop-cursor" size={26} />
      {step.id === "found" && (
        <span className="shop-owl">
          <Owl pose="inspect" />
        </span>
      )}
    </div>
  );
}

function Drawing({ tool }: { tool: Tool }) {
  if (tool === "hammer") return <Hammer size={36} strokeWidth={1.5} />;
  if (tool === "wrench") return <Wrench size={36} strokeWidth={1.5} />;
  if (tool === "shovel") return <Shovel size={36} strokeWidth={1.5} />;
  if (tool === "empty") return <span className="shop-empty" />;
  return (
    <svg className="lucide" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="10" r="1.75" />
      <path d="M10.7 8.8C9 7 9 4 11.2 2v5M13.3 8.8C15 7 15 4 12.8 2v5" />
      <path d="M10.8 11.4C8 14 7 17.5 7.6 22M13.2 11.4C16 14 17 17.5 16.4 22" />
    </svg>
  );
}
