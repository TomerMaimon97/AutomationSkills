import { Link } from "@astryxdesign/core/Link";

/** An answer as text, never as markup. Only the given records become links. */
export function Answer({ text, records = [] }: { text: string; records?: string[] }) {
  const parts = records.length ? text.split(new RegExp(`\\b(${records.join("|")})\\b`)) : [text];
  return (
    <p className="written" dir="auto">
      {parts.map((part, index) =>
        records.includes(part) ? (
          <Link key={index} href={`/${part.startsWith("TC-") ? "cases" : "bugs"}/${part}`}>
            {part}
          </Link>
        ) : (
          part
        ),
      )}
    </p>
  );
}
