// Serves the AI skill's files straight from skill/, so the site never has an
// older copy. Only these three: skill/organizers-only/ has wrong dates and
// must not be published.
import { readFileSync } from 'node:fs';

const files = {
  'hack-the-plains.zip': ['skill/hack-the-plains.zip', 'application/zip'],
  'hack-the-plains.txt': ['skill/hack-the-plains-paste.txt', 'text/plain; charset=utf-8'],
  'SKILL.md': ['skill/hack-the-plains/SKILL.md', 'text/markdown; charset=utf-8'],
};

export const getStaticPaths = () =>
  Object.entries(files).map(([file, [path, type]]) => ({ params: { file }, props: { path, type } }));

export const GET = ({ props }: { props: { path: string; type: string } }) =>
  new Response(readFileSync(props.path), { headers: { 'Content-Type': props.type } });
