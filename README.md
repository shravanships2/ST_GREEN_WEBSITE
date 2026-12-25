# ST Green Energy website

The website of ST Green Energy, rooftop solar in Agra and Mathura: https://stgreenenergy.in

- `public/` is the website itself. Only this folder goes on the web.
- `src/` holds the pages in parts: one file per page in `src/pages/`, one per section in `src/parts/`, one per blog article in `src/blog/`, the scripts
  in `src/js/`, small data in `src/data/`, the moving pictures in `src/reels/`. `src/lib/` holds the scroll scripts (GSAP, ScrollTrigger, Lenis).
- `tools/` holds the script that puts the parts together, the tests, and what the pictures were made with.

## The settings anyone can change

`public/settings.js`. On GitHub: open the file, press the pencil, change a word between the quote marks, press "Commit changes". No build is needed.

| Setting | What it does |
|---|---|
| `design3d` | The 3D design on the home page: `'loop'` plays by itself, `'scroll'` is played by the visitor's scrolling, `'picture'` stands still |
| `notice` | The line at the very top: its words in both languages, its first day and its last moment |
| `bookingLink` | A Make.com webhook link. Empty: the last tap of the form opens WhatsApp with the whole booking written out, to 97626 69501 |
| `kavach` | Surya Kavach: rupees for a missing unit, and its price. Left empty, the website shows neither |

## The pages

| Address | File | What it is for |
|---|---|---|
| `/` | `src/pages/index.html` | Short front page: quick booking, why us, the short story, 3D design, Surya Kavach, savings beside the booking form, our work, questions |
| `/system` | `system.html` | The full scroll story of the five parts, and the steel test |
| `/3d-design` | `3d-design.html` | The full scroll story of the 3D design, then the phone |
| `/surya-kavach` | `surya-kavach.html` | The service plan |
| `/how-solar-works` | `how-solar-works.html` | On-grid and hybrid. A plain page: the scrolling tour comes later and has its place marked in the file |
| `/blog` | `blog.html`, `src/blog/` | The articles |
| `/book` | `book.html` | The booking form on its own, for links in ads and messages |
| `/terms`, `/privacy`, 404 | the same names | Small pages, looks in `src/pages.css` |

A page file starts with its title, its description and the script blocks it needs (`<!-- js: ... -->`), then takes its sections in with `{{>name}}`.

## Changing something

1. Change the part in `src/` (never the pages in `public/` by hand: they are written over).
2. Run `python3 tools/build.py`. It writes every page and the sitemap, and says if a file or a Hindi line is missing.
3. Look at it: `python3 tools/serve.py`, then http://127.0.0.1:8791/
4. Commit and push. Cloudflare puts the new version online by itself.

| What | Where |
|---|---|
| Hero and the quick booking card | `src/parts/hero.html` |
| Why families choose ST Green | `src/parts/why.html` |
| The five parts, short and full story | `src/parts/lead.html`, `five.html`, `story.html` |
| The phone with the 3D design | `src/parts/phone.html`, `src/js/_phone.js` |
| Surya Kavach on the front page | `src/parts/kavach.html` |
| Savings and its rates | `src/parts/save.html`, `src/js/_calc.js` |
| Our work | `src/parts/work.html`, the client list in `tools/build.py` |
| Questions | `src/data/faq.json` |
| The booking form | `src/js/_form.js`, the popup in `_popup.js` |
| Labels on the pictures | `tools/labels.py` |
| Hindi | `src/data/hi.json` |
| Looks | `src/more.css` (new sections), `src/new.css` (the rest) |

**An article for the blog.** Copy a file in `src/blog/`, keep its first lines (title, description, tag, date, picture, each also in Hindi) and write the text
once in English and once in Hindi. `<!-- status: draft -->` shows a "Draft" mark and keeps the article out of Google. Take that line away when it is approved.

**Hindi.** `src/data/hi.json` holds the Hindi beside every English line. After changing an English line, change its key there too:
`python3 tools/build.py --hindi` lists every line that has no Hindi. The site opens in Hindi from the switch in the header, from a link that ends
in `?lang=hi` (`stgreenenergy.in/hi` leads there, good for Hindi ads), and on phones that are set to Hindi.

**Terms and privacy.** Both pages say "Draft" until their version and date are written in `VERSIONS` in `tools/build.py`. The purchase order and
its QR code point to `stgreenenergy.in/terms`. When the terms change, keep the old version on the page with its date.

**Site photos.** Put the photo in `public/img/` (1200 x 900, WebP or JPG) and write its name beside the client in `CLIENTS` in
`tools/build.py`. The "Sample image" tag goes away by itself.

**A new version of any picture gets a new file name.** Browsers keep pictures for a month.

**A copy for a preview inside Claude:** `python3 tools/build.py --preview <folder>` (the same pages, their reels as text files, and a small switch for the
three ways the phone can play).

## Bookings

What a visitor answers is kept while he looks around: the bill he taps on the front page, the PIN code, the day. Every form on every page already knows it.

With a `bookingLink`, every booking goes there, with the exact bill and plant size (`bill_exact`, `plant_kw`) when the visitor has used the savings slider,
and the language he read the page in (`language`: `en` or `hi`), so the reply can use the same. `tools/form-to-sheet.gs` is a ready script for a Google Sheet.

The popup form never scrolls: `src/js/_popup.js` packs it tighter until it fits the screen. After changing the form, run
`node tools/tests/popup.cjs`: it tries 19 screen sizes.

A savings result can be sent on: `stgreenenergy.in/?bill=4200#calc` opens the slider at that bill (`&for=shop`, `school`, `hosp` or `mill` for a
business). After a booking the visitor can put the visit in his calendar and save our number (`public/st-green-energy.vcf`, written by the build).

## Cloudflare

Production branch `main`, no framework, build command empty, build output directory `public`. Every other branch gets its own preview address.
`public/_redirects` leads the addresses of the old website to the new ones.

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
| The house that stands out of the phone: going up (64), its day (13) | `src/reels/pop/`, `popday/` | `tools/media/3d/pop8.py`, `export8.py` |
| The golden shield turning (32) | `src/reels/shield/` | `tools/media/3d/shield8.py`, `export8.py` |
| The brush over the dusty panel (56) | `src/reels/wash/` | `tools/media/3d/why8.py`, `export8.py` |
| The four pictures of "Why families choose ST Green", the two houses of "How solar works" | `public/img/why/`, `how/` | `tools/media/3d/why8.py`, `export8.py` |
| The two steels of the steel test | `public/img/steel-*.webp`, `rust.webp` | `tools/media/3d/plate7.py`, `rusttile.py` |

**One file per reel.** The build packs every folder of `src/reels/` into one file in `public/reels/`, a few pictures over the whole length first,
so a phone makes a few requests instead of hundreds and can show a film while it is still arriving. The file name changes with its
content. `src/js/_reel.js` reads them, `src/js/_strip.js` plays them, `src/js/_roof.js` lets the finished roof be turned by hand, `src/js/_alive.js` draws the
current in the wires, the inverter's display and the light over the panels, `src/js/_play.js` is the Play button (a link that ends in
`?play` starts the story on its own and loops it, for a screen in the office). `tools/media/3d/jobs/` holds the exact commands.

## Tests

With `python3 tools/serve.py` running: `text.cjs` (every approved line stands on one of the pages), `hindi.cjs` (both languages complete, the place on the
page is kept), `fit.cjs` (every page at eight screen sizes in both languages), `popup.cjs` (the form never scrolls), `carry.cjs` (the answers go along from page
to page and into the message), `settings.cjs` (everything `settings.js` can change, the top line on five dates, a booking sent to a link), `turn.cjs` (the roof turned by hand), `try.cjs` (the steel test), `memory.cjs` (how many pictures a phone holds at once),
`smooth.cjs` (pictures a second while scrolling). `PAGE=/system node tools/tests/places.cjs ...` takes screenshots of any page.
