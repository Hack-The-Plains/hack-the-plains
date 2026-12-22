# Hack the Plains

Event site. Astro, static. The only client JavaScript is the Share button, copying the address from email buttons, copying the AI skill's text, and closing schedule days on phones.

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # output in dist/
npm run check    # lists unwritten copy, TBDs, and empty links
npm run compress # shrinks SVGs and PNGs in public/; run after adding any
```

## Editing content

All text lives in `src/data/`:

| File | Page |
| --- | --- |
| `event.yaml` | Dates, venue, registration, hosts, contact |
| `schedule.yaml` | Schedule |
| `faq.yaml` | FAQ |
| `sponsors.yaml` | Sponsor logos on the home page (hidden while empty) |
| `sponsorship.yaml` | `/sponsor` |
| `guide.yaml` | `/guide` (times repeat `schedule.yaml`) |
| `setup.yaml` | `/setup` and its pages (accounts, tools) |
| `hardware.yaml` | `/hardware` (boards, parts) |

The AI skill on `/setup/ai-coding-tools` comes from `skill/`. Edit `skill/hack-the-plains/SKILL.md`, then run `scripts/build-skill.sh`.

Text starting with `COPY:` shows on the site with a dashed outline until replaced.

To open registration, set `registration.status: open` and `registration.url` in `event.yaml`.

`registration.spots_remaining` sets the count in the yellow strip at the top of every page. It is updated by hand and hidden at 0, when blank, or while registration is not open.

## Theme

Follows the AU Mesh x IEEE Hackathon brand guidelines: The Grid on blue as
the ground, white blocks for text, Acumin Pro and Auger Mono. Colors and
faces are in `src/styles/theme.css`. Keep the contrast notes in that file true.

The brand fonts are Adobe Fonts. Libre Franklin and DM Mono stand in until a
kit is added (see the comment in `Layout.astro`).

## Images

Put them in `public/` and reference them by path.

| Asset | Where | Notes |
| --- | --- | --- |
| Event logo | `public/logo.svg` (full lockup) and `public/logo-mark.svg` (same file with the host marks removed), set in `event.yaml` | SVG |
| Schematic symbols | `public/symbols/`, exported from KiCad by `scripts/export-symbols.py`; placed in `src/components/Symbols.astro` | SVG |
| Setup and guide icons | `public/link-icons.svg` | Simple Icons (CC0) and Feather (MIT), set by `icon` in `setup.yaml` and `guide.yaml` |
| Tab icon | `public/favicon.svg` | The H from the logo, readable at 16px |
| Home screen icon | `public/apple-touch-icon.png` | 180px PNG of the square logo |
| Social image | `public/og.png` | 1200x630, made from `scripts/og.html` (command inside) |
| Parking map | `public/parking-map.webp` | From `scripts/parking-map.html` (command inside); keep the OpenStreetMap credit |
| Entrance photo | `public/entrances.jpg`, with a smaller `.avif` copy | Auburn Engineering photo, cropped, with the two doors circled |
| Host and partner logos | `public/logos/`, set `logo` in `event.yaml` | SVG or WebP, 48px tall on screen |
| Sponsor logos | `public/logos/sponsors/` | SVG, 56px tall on screen |

## Deploy

Pushing to `main` deploys to GitHub Pages at https://hacktheplains.org.

Link to files in `public/` through `url()` from `src/lib/url.ts`.
