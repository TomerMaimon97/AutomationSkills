import { Heading } from "@astryxdesign/core/Heading";
import { Icon } from "@astryxdesign/core/Icon";
import { Link } from "@astryxdesign/core/Link";
import { Text } from "@astryxdesign/core/Text";
import type { LucideIcon } from "lucide-react";

import { useSeen } from "./useSeen";

export interface CardItem {
  icon: LucideIcon;
  name: string;
  text: string;
  href: string;
}

/** Cards in a grid. The whole card opens its link. */
export function Cards({ items }: { items: CardItem[] }) {
  const { ref, isSeen } = useSeen<HTMLUListElement>();
  return (
    <ul ref={ref} className="cards arriving" data-seen={isSeen || undefined}>
      {items.map(({ icon, name, text, href }) => (
        <li key={name} className="card">
          <Icon icon={icon} />
          <Heading level={3}>
            <Link color="primary" href={href}>
              {name}
            </Link>
          </Heading>
          <Text as="p" color="secondary">
            {text}
          </Text>
        </li>
      ))}
    </ul>
  );
}
