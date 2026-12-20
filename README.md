# Optima Elevator — 3D website (off-white light theme)

Redesign of `optima-elevators-v6.html`. All 3D elements were modelled and rendered in **Blender** first, then used in the site.

## Run it
The 3D hero loads `hero.glb`, so open the site through a web server (not by double-clicking):

```
cd <this folder>
python3 -m http.server 8080      # then open http://localhost:8080
```

Any static host works (GitHub Pages, Netlify, cPanel). Opened straight from disk, the page still works but shows the rendered poster (`hero_poster.webp`) instead of the live 3D scene.

## What is inside (everything is in one flat folder, no sub-folders)
| File | What |
|---|---|
| `index.html` | the whole page, with AI-search markup (see below) |
| `style.css` | off-white light theme, loader, cursor, layout |
| `main.js` | loader, smooth scroll, cursor, scroll effects, turntables, scroll-film |
| `hero3d.js`, `gsap.min.js`, `ScrollTrigger.min.js`, `lenis.min.js` | libraries (bundled, no CDN) |
| `hero.glb` | lobby + lift hero scene built in Blender (doors open on scroll) |
| `turn-passenger/hospital/goods/hydraulic.webp` | 360° product turntables (16 Blender frames per sprite sheet) |
| `seq-a.webp`, `seq-b.webp` | scroll film "how a traction lift moves" (24 Blender frames, 12 per sheet) |
| `hero_poster.webp`, `about.webp`, `cop.webp`, `dda.webp`, `svc1-3.webp`, `og.jpg`, `logo.jpg` | Blender stills and logo |
| `*.woff2` | Outfit font (3 weights), self-hosted |
| `llms.txt`, `llms-full.txt` | plain-text company summary for AI assistants |
| `robots.txt`, `sitemap.xml` | crawlers, including AI crawlers, allowed |
| `lib.py`, `parts.py`, `hero.py`, `renders.py` | Blender source (not used by the website) |

## Effects
- **Loader (every load/refresh):** OPTIMA letters, cabin rising in a shaft, 000→100 counter with floor indicator, then the lift doors open onto the site.
- **Cursor (mouse only):** dot + ring that grows on links, "View" label on products, soft orange spotlight following the pointer, magnetic buttons, card tilt and glow.
- **Scroll:** smooth scrolling, pinned 3D hero (doors open, camera moves into the cabin), scroll-driven Blender film "How a traction lift moves", line-by-line headings, parallax images, counters, word-by-word statement, services hover preview.
- Respects `prefers-reduced-motion`; touch devices get no custom cursor.

## AI / LLM search
JSON-LD (`LocalBusiness`, `OfferCatalog` of 9 lift types and services, `WebSite`, `FAQPage`), a visible FAQ, an "at a glance" block, semantic HTML, `llms.txt`, `llms-full.txt`, and `robots.txt` that allows GPTBot, ClaudeBot, PerplexityBot, Google-Extended and others.

## Before you publish
- The canonical URL, `sitemap.xml`, `llms.txt` and og:image use `https://optimaelevators.in/`. Replace it if the site is hosted elsewhere.
- Product and service links point to the existing pages on optimaelevators.in.
- Facts (phone, address, 5+ years, 24/7, lifetime maintenance) are taken from the original site; nothing was invented.

## Re-render a Blender element
```
pip install bpy
python3 renders.py stills        # also: turn_passenger | turn_hospital | turn_goods | turn_hydraulic | seq
python3 hero.py glb                      # hero.glb ;  hero.py poster -> hero poster
```
Paths inside the scripts point to `/home/claude/web3d`; change them to your folder.


## Scroll feel (v3)
- Desktop: Lenis smooth scroll + soft snap (a section glides into place when you stop near its top). Phones: native momentum + CSS `scroll-snap proximity`.
- To turn the snap off: in `main.js` set `var SNAP = true;` to `false`.
- Product lifts do not auto-rotate: move the mouse across a card, or drag sideways on touch.
