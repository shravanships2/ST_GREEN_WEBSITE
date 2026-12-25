# ST Green Energy website

The website of ST Green Energy, rooftop solar in Agra and Mathura: https://stgreenenergy.in

- `public/` is the website itself. Only this folder goes on the web.
- `src/` holds the page in parts: one file per section, the scripts in `src/js/`, small data in `src/data/`, the moving pictures in `src/reels/`. `src/lib/` holds the scroll scripts (GSAP,
  ScrollTrigger, Lenis). The build puts them inside the page, so the scroll story never waits for a file.
- `tools/` holds the script that puts the parts together, and what the pictures were made with.

## Changing something

1. Change the part in `src/` (never `public/index.html` by hand: it is written over).
2. Run `python3 tools/build.py`. It writes `public/index.html` and says if a file is missing.
3. Commit and push. Cloudflare Pages puts the new version online by itself.

| What | Where |
|---|---|
| Hero, the five parts, "With every plant" | `src/top.html` |
| 3D design | `src/app.html` |
| Savings and its rates | `src/calc.html`, `src/js/_calc.js` |
| Our work | `src/work.html`, the client list in `tools/build.py` |
| Questions | `src/data/faq.json` |
| Free site visit, the form | `src/book.html`, `src/js/_form.js` |
| The steel test ("Go on. Scratch it.") | `src/try.html`, `src/js/_scratch.js` |
| Labels on the pictures | `tools/labels.py` |
| Hindi | `src/data/hi.json` |
| Terms, privacy, page not found | `src/pages/`, looks in `src/pages.css` |
| Looks | `src/new.css` |

**Hindi.** `src/data/hi.json` holds the Hindi beside every English line of the page. After changing an English line, change its key there too:
`python3 tools/build.py --hindi` lists every line that has no Hindi. The page opens in Hindi from the switch in the header, from a link that ends
in `?lang=hi` (`stgreenenergy.in/hi` leads there, good for Hindi ads), and on phones that are set to Hindi.

**Terms and privacy.** Both pages say "Draft" until their version and date are written in `VERSIONS` in `tools/build.py`. The purchase order and
its QR code point to `stgreenenergy.in/terms`. When the terms change, keep the old version on the page with its date.

**Site photos.** Put the photo in `public/img/` (1200 x 900, WebP or JPG) and write its name beside the client in `CLIENTS` in
`tools/build.py`. The "Sample image" tag goes away by itself.

**A copy for a preview inside Claude:** `python3 tools/build.py --preview <folder>` (the same page, its reels as text files).

**A new version of any picture gets a new file name.** Browsers keep pictures for a month.

## Bookings

With `FORM_ENDPOINT` empty in `src/js/_head.js`, the last tap of the form opens WhatsApp with the whole booking written out, to 97626 69501.
Put a Make.com webhook link there and bookings go to Make.com instead, with the exact bill and plant size (`bill_exact`, `plant_kw`) when the
visitor has used the savings slider, and the language he read the page in (`language`: `en` or `hi`), so the reply can use the same. `tools/form-to-sheet.gs` is a ready script for a Google Sheet.

The popup form never scrolls: `src/js/_popup.js` packs it tighter until it fits the screen. After changing the form, run
`node tools/tests/popup.cjs` (with `python3 -m http.server 8791 --directory public` running): it tries 19 screen sizes.

A savings result can be sent on: `stgreenenergy.in/?bill=4200#calc` opens the slider at that bill (`&for=shop`, `school`, `hosp` or `mill` for a
business). After a booking the visitor can put the visit in his calendar and save our number (`public/st-green-energy.vcf`, written by the build).

## Cloudflare Pages

Production branch `main`, no framework, build command empty, build output directory `public`. Every other branch gets its own preview address.

## The film of the two steels

`src/reels/film/` holds the pictures that the scroll plays: the camera flies from the structure to its front pillar (54 pictures), the
Pre-GI pillar slides in beside it (`public/img/pillar/pre-gi.webp`), then the weather of some years (133 pictures). Where the camera stood in each one is in
`src/data/film.json`. It starts exactly on the picture before it, `kw3b-bare`, which comes from the same 3D scene: change one and the other
has to be made again. The scripts are in `tools/media/3d/film/`: `one.py` is the scene, `render.sh` the order, `film6.py` mixes the weather,
`export6.py` writes what the page needs. `node tools/tests/film.cjs 1440 900 d 0.1 0.6 16` shows the shot picture by picture.

The rain, the drops, the lightning and the moving clouds are not in the pictures: the page draws them (`src/js/_rain.js`, `src/js/_film.js`), so
they go on while the visitor rests. The clouds are 24 pictures each for the three places where the scroll rests (`src/reels/sky1` to `sky3`).

## The other moving pictures

| What | Pictures | Made by |
|---|---|---|
| Anchoring: drill, fill, bolt, done (64) | `src/reels/anchor/` | `tools/media/3d/anchor7.py`, `export_anc.py` |
| The roof going up (44), turning (60), its day (13) | `src/reels/build/`, `spin/`, `day/` | `tools/media/3d/roof7.py`, `export_roof.py` |
| The two steels of the steel test | `public/img/steel-*.webp`, `rust.webp` | `tools/media/3d/plate7.py`, `rusttile.py` |

**One file per reel.** The build packs every folder of `src/reels/` into one file in `public/reels/`, a few pictures over the whole length first,
so a phone makes 47 requests for the whole page instead of 480 and can show a film while it is still arriving. The file name changes with its
content. `src/js/_reel.js` reads them, `src/js/_strip.js` plays them, `src/js/_roof.js` lets the finished roof be turned by hand, `src/js/_alive.js` draws the current in the wires, the
inverter's display and the light over the panels, `src/js/_play.js` is the Play button (a link that ends in
`?play` starts the story on its own and loops it, for a screen in the office). `tools/media/3d/jobs/` holds the exact commands.

## Tests

With `python3 -m http.server 8791 --directory public --bind 127.0.0.1` running: `text.cjs` (every approved line stands on the page), `hindi.cjs`
(both languages complete, the place on the page is kept), `fit.cjs` (twelve screen sizes in both languages), `popup.cjs` (the form never scrolls),
`carry.cjs` (savings into the booking and the message), `turn.cjs` (the roof turned by hand), `try.cjs` (the steel test), `memory.cjs` (how many
pictures a phone holds at once), `smooth.cjs` (pictures a second while scrolling).
