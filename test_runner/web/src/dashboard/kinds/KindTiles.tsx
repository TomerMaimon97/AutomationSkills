import { Heading } from "@astryxdesign/core/Heading";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import { useState } from "react";

import { useSeen } from "../../components/useSeen";
import { useLanguage } from "../../language/Language";
import "./kinds.css";
import { Scene, type KindId } from "./Scene";

/** Each kind of test as a tile with a small scene. The whole tile opens the tests. */
export function KindTiles({ items }: { items: readonly { id: KindId; href: string }[] }) {
  return (
    <ul className="kinds">
      {items.map((item) => (
        <Tile key={item.id} {...item} />
      ))}
    </ul>
  );
}

function Tile({ id, href }: { id: KindId; href: string }) {
  const { name, text } = useLanguage().texts.dashboard.project.kinds[id];
  const { ref, isSeen } = useSeen<HTMLLIElement>();
  const [plays, setPlays] = useState(0);
  const playAgain = () => setPlays((count) => count + 1);
  return (
    <li
      ref={ref}
      className="card kind"
      data-kind={id}
      data-seen={isSeen || undefined}
      onPointerEnter={playAgain}
      onFocus={playAgain}
    >
      {/* A new key plays the scene from its start. */}
      <Scene key={plays} of={id} />
      <Heading level={3}>
        <Link color="primary" href={href}>
          {name}
        </Link>
      </Heading>
      <Text as="p" color="secondary">
        {text}
      </Text>
    </li>
  );
}
