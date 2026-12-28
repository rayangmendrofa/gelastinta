# GelasTinta

**[gelastinta.com](https://gelastinta.com)** — the personal website of **Rayang T Mendrofa**, mechanical engineer
(BEng, University of Exeter · MSc Mechanical Engineering, University College London).

> *GelasTinta* — "a glass of ink": a metaphorical vessel where ideas flow like ink, shaped by
> structure yet free in spirit.

GelasTinta is a notebook of engineering work and curiosity: research, prototypes, CAD, hobby builds,
and *Talks* — reviews of scientific papers told with a personal take, somewhere between logic and laughter.

## What's on the site

| Section | What you'll find |
|---|---|
| [Home](https://gelastinta.com/) | The idea behind GelasTinta, featured work and the latest talks |
| [Projects](https://gelastinta.com/projects/) | Dissertations, hobby builds, infographics and 360° CAD models |
| ↳ [MSc dissertation](https://gelastinta.com/projects/msc-dissertation/) | Bio-inspired pneumatic soft actuators for underwater robots (UCL) |
| ↳ [BEng dissertation](https://gelastinta.com/projects/beng-dissertation/) | Constructing and analysing a modified prosthetic hand (Exeter) |
| ↳ [InMoov hand](https://gelastinta.com/projects/inmoov-hand/) | Hobby replication of Gaël Langevin's open-source InMoov robot hand |
| ↳ [Fly brain on sugar](https://gelastinta.com/projects/fly-brain-sugar/) | Hobby simulation: the published whole-brain model of the fruit fly (Shiu et al. 2024), fed sugar and replayed spike by spike |
| ↳ [Gesture Music](https://gelastinta.com/projects/gesture-music/) | Hobby build: a webcam instrument played with hand signs ([code](https://github.com/rayangmendrofa/OpenCV-handsign-midi)), with its handbook |
| ↳ [PLC batch station](https://gelastinta.com/projects/plc-batch-station/) | Industry project: PLC control of a heated batch tank in IEC 61131-3 Structured Text, tested on a virtual plant ([code](https://github.com/rayangmendrofa/plc-batch-station)), with a 3D tank, the KiCad I/O board and its report |
| ↳ [GH-1 Tropical Greenhouse](https://gelastinta.com/projects/gh1-greenhouse/) | Industry project: PLC control of a 1,000 m² tropical greenhouse (irrigation, fertigation, climate) in IEC 61131-3 Structured Text, tested on a virtual plant ([code](https://github.com/rayangmendrofa/horticulture-farm-plc)), with a browser game that runs the same program ([play](https://gelastinta.com/projects/gh1-greenhouse/play/)) |
| [Talks](https://gelastinta.com/talks/) | Paper reviews with interactive figures and a personal take |
| ↳ [Skin effect](https://gelastinta.com/talks/skin-effect/) | *Skin in the Game* — light piling up at one edge of a lossy photonic walk, and how noise speeds the drift |
| ↳ [Voyager 1, one light day](https://gelastinta.com/talks/voyager-light-day/) | *A Day Away* — Voyager 1 becomes the first spacecraft one light day from Earth, and what it carries |
| ↳ [Flying Roadster](https://gelastinta.com/talks/flying-roadster/) | *Five Seconds of Wind* · the physics of Tesla’s flying Roadster, from fan suction and a thruster mixer to its 10,000 psi nitrogen tank |
| ↳ [Crowd Oscillations](https://gelastinta.com/talks/crowd-oscillations/) | *Eighteen Seconds a Lap* · why packed crowds start to orbit, from four San Fermín festivals to a model of odd friction |
| ↳ [WaveFunctionCollapse](https://gelastinta.com/talks/wavefunction-collapse/) | *Sudoku on Steroids* · how WaveFunctionCollapse draws a level, with a working WFC in the page |
| ↳ [Edible Battery](https://gelastinta.com/talks/edible-battery/) | *A Battery You Could Eat* · the first edible rechargeable battery, from vitamin B2, quercetin, gold leaf, nori and beeswax |
| ↳ [Riemann Hypothesis](https://gelastinta.com/talks/riemann-hypothesis/) | *Proved, Checked, Not Yet Understood* · a Lean certified proof of the Riemann Hypothesis, found working with Claude, and why nobody can yet explain it |
| ↳ [Learning brain](https://gelastinta.com/talks/learning-brain/) | *Practice Makes Plastic* — brain cells changing after a finger tapping lesson, seen with ultra high gradient MRI |
| ↳ [Origami robot](https://gelastinta.com/talks/origami-robot/) | *Folded Twice, Moves Eight Ways* — a bistable origami robot driven by uneven magnetic fields |
| ↳ [Cyberpunk implants](https://gelastinta.com/talks/cyberpunk-implants/) | *Chrome and Consequences* — the science and fiction of Cyberpunk 2077 and Edgerunners’ implants |
| ↳ [Fly connectome](https://gelastinta.com/talks/fly-connectome/) | *The Whole Fly, Wired* — mapping, simulating and comparing fruit fly brains (three papers) |
| ↳ [Hair clip fish](https://gelastinta.com/talks/hair-clip-fish/) | *Snap Out of It* — a robot fish that swims on a bistable hair clip mechanism |
| ↳ [Modular legs](https://gelastinta.com/talks/modular-legs/) | *Microbot is not quite Micro* — reconfigurable robot legs that design themselves |
| ↳ [Dream puzzles](https://gelastinta.com/talks/dream-puzzles/) | *Inception, but for Homework* — solving puzzles inside your dreams |
| ↳ [Project Hail Mary](https://gelastinta.com/talks/project-hail-mary/) | *Amaze, Amaze, Amaze* — the science (and the heart) of the story |
| ↳ [Navier–Stokes](https://gelastinta.com/talks/navier-stokes/) | *Mathematician vs Clanker* — the Millennium Prize question |
| ↳ [Necrobotics](https://gelastinta.com/talks/necrobotics/) | When necromancy leaves the game and enters the skill tree |
| ↳ [Coke-headed salmon](https://gelastinta.com/talks/crack-headed-salmon/) | Pharmaceutical pollution and fish behaviour |
| ↳ [Cooking and science](https://gelastinta.com/talks/cooking-and-science/) | The physics of a perfect cacio e pepe |
| [Products](https://gelastinta.com/products/) | Products & Services: explainer packages, things from the workshop, and work in progress with [rtechm.com](https://rtechm.com) |
| [Author](https://gelastinta.com/author/) | Background, education, skills and life around the studies |

Readers can leave comments on every Talk and project write-up.

## How the site is built

A small, dependency-light static site:

- **Pages** — hand-composed HTML pages in `src/pages/`, one file per page.
- **Assets** — photographs, renders, papers and video clips in `src/assets/`.
- **Build** — `build.mjs` turns the pages into a static site in `public/`: clean URLs, optimised
  links, and interactive pages pre-rendered so they load instantly and are readable by search engines.
  Photos are published as WebP no larger than they appear on screen (`src/image-widths.json`), and
  the build writes each page's link-preview card (title, summary, picture), `sitemap.xml`,
  `robots.txt` and a branded 404 page.
- **Interactivity** — a tiny script (`src/runtime/dc-lite.js`) powers slideshows, the CAD viewer,
  poster zoom, charts and expandable explanations. No framework.
- **Motion** — page animations use [Anime.js](https://animejs.com/) (MIT licence) and respect the
  visitor's *reduce motion* setting.
- **Comments** — a serverless function (`netlify/functions/comments.mts`) backed by Netlify Blobs.
  Commenters register with a name and email; emails are private and never shown on the site.
- **Hosting** — [Netlify](https://www.netlify.com/), deployed automatically from the `main` branch.

```bash
npm install        # once
npm run build      # build the site into public/
npm run preview    # preview at http://localhost:4173 (comments need Netlify)
```

## Updates and automation

All writing, research, photography and project work on GelasTinta is by the author.

Publishing is automated. Routine site maintenance — converting edited pages, adding new pages
and images, rebuilding, and pushing to this repository — is handled with the help of
[Claude](https://claude.ai) by Anthropic. Every push to `main` triggers a fresh Netlify build, so
new content goes live within a minute or two.

### Newsletter
Each talk, the Talks page and the Products page have a newsletter signup. Addresses go to the Netlify Function `/api/newsletter` and are stored once each in the Netlify Blobs store `newsletter` (Netlify → Data & Storage → Blobs). They are only used to email new talks.

### Study packs
The GelasTinta study packs live at `/packs/<pack>/` (for example `/packs/mechanics/`). Everyone gets a free sample: the first sheet of each course is open and the other sheets show an unlock card. Buyers pay on Ko-fi (USD); Ko-fi calls `/api/kofi`, the sale is saved in the Netlify Blobs store `packs-buyers`, and the buyer signs in with a link sent to their email. The full packs sit in `packs-data/` encrypted, so this public repository holds nothing readable; the function `netlify/functions/packs.mts` decrypts a pack only for a signed in buyer and stamps their name in it.

- Prices, items and Ko-fi shop codes: `lib/packs-config.mjs`
- Rebuild the samples and encrypted files after a pack changes: `PACKS_KEY=... node scripts/build-packs.mjs <folder with the built packs>`
- Settings on Netlify: `PACKS_KEY`, `KOFI_VERIFICATION_TOKEN`, optional `RESEND_API_KEY` for sign in emails (see `lib/packs-core.mjs`)
- Owner tools (grant a pack by hand, refunds, buyer and order lists): `/api/packs/admin` (see `netlify/functions/packs-api.mts`)
- The site layer in `src/static/packs-ui/` is added to every pack as it is served, so it reaches the sample and the full packs without a rebuild: a strip back to gelastinta.com, a phone friendly header, a course index on the library, each lesson as a book you turn page by page (the slides stay under Slides), and the sample bar styles. Bump `LAYER_V` in `packs.mts` after changing it.

### Link previews
Index pages (home, Projects, Talks, Products, About) and the study packs share a card with the GelasTinta character, made from the owner's pixel scenes by `node tools/og_cards.mjs --fonts <fonts.css>` into `src/og-cards/` (needs Playwright). Talk and project articles keep their own hero picture (`img` in `META` in `build.mjs`).

## Credits

- InMoov is an open-source project created by [Gaël Langevin](https://inmoov.fr/); the hand on this
  site is a hobby replication, not an original design.
- The fly-brain hobby page replays the published model of Shiu et al. (Nature, 2024; MIT-licensed
  code) built from the FlyWire connectome; full sources are listed on the page.
- Papers reviewed in *Talks* are cited and linked on each article page.
- Animation library: [Anime.js](https://animejs.com/) by Julian Garnier (MIT).
- Typefaces: Bricolage Grotesque, Newsreader and JetBrains Mono (Google Fonts).

## Contact

- Email: [mendrofarayang@gmail.com](mailto:mendrofarayang@gmail.com)
- LinkedIn: [linkedin.com/in/raysmendrofa](https://www.linkedin.com/in/raysmendrofa/)

© 2026 Rayang T Mendrofa. All rights reserved for site content, writing and images.
