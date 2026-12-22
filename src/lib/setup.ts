// Turns setup.yaml into pages for /setup and its sidebar.
import setup from '../data/setup.yaml';

// "Arduino IDE (C/C++)" becomes arduino-ide.
export const slug = (s: string) =>
  s.toLowerCase().replace(/\(.*?\)/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

export type Page = { title: string; icon: string; path: string; text?: string; tools: any[]; split: boolean };
export type Group = { title: string; text?: string; split: boolean; pages: Page[] };

const page = (p: any, tools: any[], split: boolean): Page =>
  ({ title: p.title, icon: p.icon, path: `/setup/${slug(p.title)}`, text: p.text, tools, split });

export const groups: Group[] = setup.parts.map((p: any) => ({
  title: p.title,
  text: p.text,
  split: !!p.split,
  pages: p.split ? p.tools.map((t: any) => page(t, [t], true)) : [page(p, p.tools, false)],
}));
export const pages = groups.flatMap((g) => g.pages);
export const intro: string = setup.intro;
export const credit: string = setup.credit;
