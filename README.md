# ST Green Energy website

The website of ST Green Energy, rooftop solar in Agra and Mathura: https://stgreenenergy.in

- `public/` is the website itself. Only this folder goes on the web.
- `src/` holds the page in parts: one file per section, the scripts in `src/js/`, small data in `src/data/`. `src/lib/` holds the scroll scripts (GSAP,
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
| Labels on the pictures | `tools/labels.py` |
| Looks | `src/new.css` |

**Site photos.** Put the photo in `public/img/` (1200 x 900, WebP or JPG) and write its name beside the client in `CLIENTS` in
`tools/build.py`. The "Sample image" tag goes away by itself.

**A new version of any picture gets a new file name.** Browsers keep pictures for a month.

## Bookings

With `FORM_ENDPOINT` empty in `src/js/_head.js`, the last tap of the form opens WhatsApp with the whole booking written out, to 97626 69501.
Put a Make.com webhook link there and bookings go to Make.com instead. `tools/form-to-sheet.gs` is a ready script for a Google Sheet.

The popup form never scrolls: `src/js/_popup.js` packs it tighter until it fits the screen. After changing the form, run
`node tools/tests/popup.cjs` (with `python3 -m http.server 8791 --directory public` running): it tries 19 screen sizes.

## Cloudflare Pages

Production branch `main`, no framework, build command empty, build output directory `public`.

## The film of the two steels

`public/img/pillar/` holds the pictures that the scroll plays: the camera flies from the structure to its front pillar (54 pictures), the
Pre-GI pillar slides in beside it (`pre-gi.webp`), then the weather of some years (133 pictures). Where the camera stood in each one is in
`src/data/film.json`. It starts exactly on the picture before it, `kw3b-bare`, which comes from the same 3D scene: change one and the other
has to be made again. The scripts are in `tools/media/3d/film/`: `one.py` is the scene, `render.sh` the order, `film6.py` mixes the weather,
`export6.py` writes what the page needs. `node tools/tests/film.cjs 1440 900 d 0.1 0.6 16` shows the shot picture by picture.
