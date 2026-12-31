/** The titles that a list has shown. The page of a record shows its title before the rest loads. */
const titles = new Map<string, string>();

export function remember(path: string, records: readonly { id: string; content: { title: string } }[]) {
  for (const { id, content } of records) titles.set(`${path}/${id}`, content.title);
}

export function knownTitle(path: string, id: string): string | undefined {
  return titles.get(`${path}/${id}`);
}
