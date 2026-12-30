import { useId } from "react";

export type Pose = "rest" | "walk" | "inspect" | "think" | "held" | "fall" | "land";

/** Inspector Hoot: an owl robot in a deerstalker and a caped coat. The styles move its parts. */
export function Owl({ pose }: { pose: Pose }) {
  // Two owls can be on one page, and each needs a pattern of its own.
  const check = useId();
  return (
    <svg className="owl" data-pose={pose} viewBox="0 0 120 136" aria-hidden="true">
      <defs>
        <pattern id={check} width="12" height="12" patternUnits="userSpaceOnUse">
          <rect className="owl-coat" width="12" height="12" />
          <path className="owl-check" d="M0 3h12M3 0v12" />
          <path className="owl-stripe" d="M0 9h12M9 0v12" />
        </pattern>
      </defs>
      <path className="owl-dust" d="M26 126l-12-6M22 132H8M92 126l12-6M96 132h14" />
      <g className="owl-foot owl-foot-left">
        <path className="owl-signal" d="M46 120v8M37 131q9-8 18 0M46 125v6" />
      </g>
      <g className="owl-foot owl-foot-right">
        <path className="owl-signal" d="M70 120v8M61 131q9-8 18 0M70 125v6" />
      </g>
      <g className="owl-body">
        <path fill={`url(#${check})`} d="M33 74q-9 26-5 46 30 8 60 0 4-20-5-46z" />
        <path className="owl-line" d="M58 96v27" />
        {/* The robot's chest shows between the two halves of the cape. */}
        <path className="owl-metal" d="M46 78h24l-3 24q-9 5-18 0z" />
        <circle className="owl-rivet" cx="51" cy="84" r="1.4" />
        <circle className="owl-rivet" cx="65" cy="84" r="1.4" />
        <circle className="owl-light" cx="58" cy="93" r="3.4" />
        <path fill={`url(#${check})`} d="M52 72q-27-1-31 31 14 7 26 1 2-18 5-32z" />
        <path fill={`url(#${check})`} d="M64 72q27-1 31 31-14 7-26 1-2-18-5-32z" />
        <path className="owl-scarf" d="M37 71q21 12 42 0l2 7q-23 12-46 0z" />
        <g className="owl-head">
          <path className="owl-feather" d="M24 24q8 8 34 8t34-8q4 14 1 26-3 25-35 25T23 50q-3-12 1-26z" />
          <circle className="owl-face" cx="43" cy="49" r="16" />
          <circle className="owl-face" cx="73" cy="49" r="16" />
          <g className="owl-eye">
            <circle className="owl-white" cx="43" cy="49" r="10" />
            <circle className="owl-pupil" cx="45" cy="50" r="5" />
            <circle className="owl-white owl-plain" cx="47" cy="48" r="1.6" />
          </g>
          {/* The other eye is a lamp. */}
          <g className="owl-eye owl-lamp">
            <circle className="owl-metal" cx="73" cy="49" r="11" />
            <circle className="owl-light" cx="73" cy="49" r="7" />
            <circle className="owl-pupil" cx="75" cy="50" r="2.6" />
          </g>
          <path className="owl-signal owl-beak" d="M53 56h10l-5 10z" />
          <g className="owl-antenna">
            <path className="owl-line" d="M58 10V1" />
            <circle className="owl-light" cx="58" cy="1" r="3.6" />
          </g>
          {/* The deerstalker: ear flaps, crown, its bow and the brim. */}
          <path fill={`url(#${check})`} d="M29 25q-10 4-8 19 6 3 10-2l3-15z" />
          <path fill={`url(#${check})`} d="M87 25q10 4 8 19-6 3-10-2l-3-15z" />
          <path fill={`url(#${check})`} d="M27 30Q29 8 58 8t31 22q-31 7-62 0z" />
          <path className="owl-line" d="M58 9v23" />
          <path className="owl-scarf" d="M57 10l-9-5v9zM59 10l9-5v9z" />
          <path fill={`url(#${check})`} d="M22 31q36-11 72 0 6 5 4 8-40-10-80 0-2-3 4-8z" />
        </g>
        <path className="owl-feather owl-wing" d="M27 84q-14 10-9 29 11-4 15-22z" />
        <g className="owl-arm">
          <path className="owl-feather" d="M87 84q14 6 13 21-10 1-17-13z" />
          <path className="owl-handle" d="M98 105l5-12" />
          <circle className="owl-lens" cx="107" cy="82" r="11" />
          <circle className="owl-rim" cx="107" cy="82" r="11" />
          <path className="owl-shine" d="M101 80q2-5 7-5" />
        </g>
      </g>
    </svg>
  );
}
