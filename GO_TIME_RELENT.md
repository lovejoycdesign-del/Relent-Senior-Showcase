# Go_Time_Relent

Saved Friday, Dec 11, 2026, 7:27 PM (America/New_York). Lovejoy is stopping. Resume with `Go_Time_Relent`. Preview servers on 8765, 8766, 8768, and 8770 are stopped.

Active pass is still the Page 4 Senior Showcase magazine review. Lovejoy said it is not good and will continue later with fix notes. Do not rebuild the magazine. Do not replace THE COLLECTION until Lovejoy approves a revised review.

This stop also locked Graffiti Wall as the original plate (no ¿?). Fist keeps Wall layout with fist + ¿?.

## Promotional flyers, where this pass stopped

Folder: `C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\RELENT Promotional Flyers`

Eight existing sheets, overwritten in place. Do not create new flyers, new PDFs, new PNGs, new folders, or new links.

- 18×24 and 11×17: Campaign, Artistic Movement, Exhibition Announcement, Experimental Street Poster
- Preview sheet: `Preview Sheet\RELENT_Promotional_Flyers_Preview_Sheet.jpg`
- Rebuild from `Source`: `python build_flyers.py preview` then `python build_flyers.py final`

Event line on every promotional flyer:

- Date: Spring 2027
- Time: 5:00 PM
- Location: 14000 Jericho Park Rd, Bowie, MD 20715
- Institution: Bowie State University

No May 8, 2026. No placeholder lines. The old exhibition title is gone. Where that title was printed, the line now reads `Created by: Lovejoy Visuals`.

Viewer hashes, same page: `#18-01` `#18-02` `#18-03` `#18-04` `#11-01` `#11-02` `#11-03` `#11-04` `#sheet`

## 24×36 posters, where this pass stopped

Working set is the five type posters, Face_Poster, and four new graffiti posters. Original 16:9 art was not touched.

Folder: `C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\RELENT Posters — 24x36 Final`

Kept, print PDFs in `Print\` and previews in `Previews\`:

- 01 Century — Negative
- 02 Century — Positive
- 04 The Standard
- 05 Serenity — Globe
- 12 Eclipse
- Face_Poster
- 13 Graffiti — Question
- 14 Graffiti — Fist
- 15 Graffiti — Wall
- 16 Graffiti — Source (Lovejoy’s original piece, shown complete)

Each is 24 × 36 inches, portrait, 300 DPI, CMYK, 0.125 inch bleed. Page size 24.25 × 36.25 inches. TrimBox is set when possible. Specs are in `PRINT.txt`. Rebuild with `Source\build_posters.py`. Graffiti source file: `Source\Links\graffiti-relent-source.jpg`. Style variants: `graffiti-question.jpg`, `graffiti-fist.jpg`, `graffiti-wall.jpg`.

Side display hashes on `flyers.html`: `#p01` Century Negative, `#p02` Century Positive, `#p04` The Standard, `#p05` Serenity Globe, `#p12` Eclipse, `#face` Face_Poster, `#g13`–`#g16` graffiti.

Face_Poster is `Print\Face_Poster.pdf` and `Previews\Face_Poster.jpg`. It lifts the hoodie chest print: the bone face, the red mark, and the star. RELENT is Algerian, above the Serenity Prayer. The facts read Spring 2027, 5:00 PM, and 14000 Jericho Park Rd, Bowie, MD 20715. Do not redraw the face.

The 18×24 Campaign flyer stacks Date, then Time, then Location. That file was overwritten in place.

The printed exhibition title is gone. The footer on every sheet now reads `Created by: Lovejoy Visuals`, then Bowie State University · Spring 2027. No day, time, or room.

Eclipse, the file on display: RELENT is set in Algerian, larger, directly above the Serenity Prayer. Forever Searching is removed from the poster type, including the vertical line on the right. The red stroke down the center of the eclipse artwork is removed. The prayer stays in bold italic Bodoni, in quotation marks, with no Amen. Garment prints on the flyers were not redrawn. Rebuild with `Source\build_posters.py`.

## Film, where it stopped

Story stays the warehouse-to-college journey, about 3:00, 24 fps, 16:9. Concept B is the only protagonist. Do not go back to the realistic sheets in `film/character/01` through `07`. Concepts A and C are retired. Do not put poster art behind him. Do not redesign the face, locs, red bars, plain black hoodie, pants, or sneakers.

Identity lock: `film/concepts/B-graphic-novel.jpg`, copied to `film/production/01-character/reference/B-graphic-novel.jpg`.

Foundation saved in `film/production/`:

- Turnaround, front / three-quarter / side / back: `01-character/turnaround/turnaround-sheet.jpg`
- Jointed front and side layers, rebuilt with `01-character/build_layers.py`
- Movement test: `02-animation/demo/index.html` — idle, walk toward camera, turn through the drawn views, side walk, lift and carry
- Warehouse test: `03-environments/warehouse/index.html`
- 12-scene animatic, timed to 3:00: `04-scenes/animatic/index.html`. The separate 12-panel image was not in the project folder. The animatic follows the written scene list.
- Review links: `film/production/review.html`
- After Effects script, not run yet: `01-character/rig/Build_Character_Rig.jsx`. It parents the front layers and saves `RELENT_Character_Rig.aep` beside itself. No MP4. No Premiere edit yet.

Hand-to-sleeve connection is in the side rig. Movement test, if needed: `02-animation/demo/index.html?v=16`. Keys 1–5. The live review is no longer that black-background test.

City and warehouse art is in `03-environments/world.js` and `03-environments/city/index.html?v=4`. Shots: 1 block, 2 street, 3 doorway, 4 avenue, 5 crossing, 6 dock, 7 warehouse. The doorway is the scale check: the door is taller than he is, and his feet stay on the sidewalk. Warehouse page `03-environments/warehouse/index.html` uses the same drawing.

His warehouse note stopped at “the warehouse must feel like a large.” Next session continues that interior and the city detail. Do not start the full film until he accepts this pass.

## Magazine, where it stopped

Active pass is the Page 4 Senior Showcase review, intended later to replace THE COLLECTION. Lovejoy rejected the current draft and will fix it next session. Leave `RELENT_Magazine.indd` and both PDFs as they are. Do not replace page 04 until Lovejoy approves.

Folder: `C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\RELENT Magazine — Final`

Live issue: `RELENT_Magazine.indd`, `RELENT_Magazine_Digital.pdf`, `RELENT_Magazine_Print.pdf`, and `pages\page-01.jpg` through `page-08.jpg`.

Page 4 review, needs fixes: `Page 4 Review\Page4_Senior_Showcase_Review.indd`. Preview: `Page 4 Review\page4-review.html`. Script: `Page 4 Review\Build_Page4_Review.jsx`. Background builder: `Page 4 Review\build_background.py`. Assets: `showcase-background.jpg` (reinterpreted graffiti atmosphere), `showcase-graffiti-primary.jpg` (primary design reference), `showcase-figure.png` (secondary visual only).

Primary image rule Lovejoy set: the graffiti piece is the creative foundation for the background. Reinterpret its visual language. Do not paste it behind the type. The figure is supporting content only and must not set the background.

Exhibition facts to keep: Spring 2027, 5:00 PM, 14000 Jericho Park Rd, Bowie, MD 20715, Bowie State University, Created by: Lovejoy Visuals. Title: Senior Showcase. Page label 04.

Page 6 and Page 7 reviews stay saved and were approved in direction. A new magazine is created only after the page-by-page pass and only after Lovejoy approves it.

When resuming, serve that magazine folder with `python -m http.server 8768` and open `http://127.0.0.1:8768/Page%204%20Review/page4-review.html` on the right-side display. Wait for Lovejoy’s fix notes before redesigning.

Page 7 copy as saved:

- LOVEJOY CHIROMBO on the left. Portrait upper right, full painting, cream hairline.
- “Baltimore-based Zimbabwean UI/UX design specialist, digital creative, and Founder of Lovejoy Visuals.”
- Education: Kenwood High School, Baltimore, Maryland. Bowie State University, B.S. in Visual Communication and Digital Media Arts. No “Graduate,” no concentration line, no expected-graduation line.
- Lovejoy Visuals, Founder & CEO, the company paragraph, and LOVEJOYVISUALS.COM.
- Artist statement kept in their words, opening on Baltimore and Zimbabwe.
- Closing, exact: “I came into higher education challenging many of the beliefs I arrived with. At first, I was relentless. Then I had to learn when to be relentless and when it was time to relent. This gallery is the visual reality of that realization.”

Page 6 review is still separate: `Page 6 Review\page6-review.html`. Keep black `#000000`, cream `#E8DDC5`, deep red `#8E2929`, warm ivory `#F5F2EA`, muted sand `#C8B99B`, near black `#080808`. Type: Bebas Neue Regular, Franklin Gothic Demi, Georgia Regular, Georgia Italic.

## Who and what

Lovejoy is the designer. Credit line, exact spelling: `Created by: Lovejoy Visuals`.

Brand is RELENT. Related line: Built Different. Palette is near-black ground, bone type, blood red used only as the accent. Posters are 16:9. Type sits on the left. One isolated mark sits on the right. No clothing in the posters.

## Codewords

`serenity_prayer` means, in quotation marks:

“God, grant me the serenity to accept the things I cannot change, courage to change the things I can, and wisdom to know the difference.”

`Go_Time_Relent` means reopen this file and continue from the file on display.

## How to edit

Change the image that is open on display, or the image Lovejoy inserts in chat. Overwrite that same file. Do not generate a new image and do not save a new filename unless Lovejoy explicitly says to create a new image.

Keep the heavy poster type. The thin Arial redraw of the face poster was rejected.

## Kinetic loops on the right-hand display

Same motion, about 26 seconds, then they repeat. Open both tabs on the side display. Do not rebuild them.

- Black poster: `http://127.0.0.1:8770/kinetic.html` — file `kinetic.html`
- White poster: `http://127.0.0.1:8770/kinetic-white.html` — file `kinetic-white.html`

Three more loops use the finished posters. Do not redraw their type. Each is about 8.5 seconds: the sequence, a short hold, then a fade to black. Files: `kinetic-globe.html`, `kinetic-face.html`, `kinetic-standard.html`, driven by `kinetic-poster.js`. Art is in `images/kinetic/`.

- Globe: `http://127.0.0.1:8770/kinetic-globe.html`
- Face: `http://127.0.0.1:8770/kinetic-face.html`
- Standard: `http://127.0.0.1:8770/kinetic-standard.html`

Serve the project folder with `python -m http.server 8770` if that port is down. The first frame is empty on purpose.

## Where they left off

Stopped Dec 11 evening. Next open: Page 4 Senior Showcase review on 8768 and wait for Lovejoy’s fix notes.

Graffiti Wall stays the original plate (no ¿?). Fist still matches Wall layout/type with fist + ¿? under/past RELENT. Wall rebuild path if needed: `graffiti-wall-orig.jpg` → `graffiti-wall.jpg`, then `python build_posters.py final Graffiti_Wall`. Viewer: `http://127.0.0.1:8765/flyers.html?v=wall-orig#g15` (Fist `#g14`). Leave 8765 off until asked.

Earlier work includes two recolors of the same painted portrait. The drawing, crop, and brushstrokes stay. Only the pigments change. Do not redraw the face.

Kept, bone and blood red:

`C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\images\relent-portrait-palette.png`

Page: `portrait-display.html`. Near-black ground, bone on the face and the highlights, blood red in the field behind the head.

New, gold and black, open in the other tab:

`C:\Users\LJ Chirombo\Development\RELENT Senior Showcase\images\relent-portrait-gold.png`

Page: `portrait-gold.html`. Antique gold on the face and the light behind the head. Black ground and hair. Red is only a small accent in the strokes on the right.

Source painting, do not overwrite:

`C:\Users\LJ Chirombo\.cursor\projects\c-Users-LJ-Chirombo-Development-RELENT-Senior-Showcase\assets\hero-portrait-71ecb031-2c0e-47da-b3f4-062380e7e02b.png`

Side display, when they resume: open the gold page in one tab and leave the bone page in the other. Project server is port 8765.

Earlier file that was on display:

`C:\Users\LJ Chirombo\.cursor\projects\c-Users-LJ-Chirombo-Development-Built-Different-Senior-Showcase\assets\relent-2027.jpg`

Last change on that file: `STUDIOS` was replaced with `Created by: Lovejoy Visuals`, centered above the big RELENT. Still on the poster: the huge RELENT, the rule, `2027`, `MORE THAN CLOTHES.` / `IT'S A STANDARD.`, the brush ring on the right with `RELENT` under it, and the star at the bottom left. No `EST.`

## Approved face poster

Bold master, not the Arial file:

`C:\Users\LJ Chirombo\.cursor\projects\c-Users-LJ-Chirombo-Development-Built-Different-Senior-Showcase\assets\relent-face-serenity.jpg`

Left side: `Created by: Lovejoy Visuals`, then `RELENT` with blood dripping off the letters, then `serenity_prayer`, then `MMXXIV` and a star. Right side: the distressed face, the red tag, and the star above the face. Do not switch back to `relent-face-serenity-aligned.jpg`.

## Other posters in this pass

Same assets folder:

- `forever-searching-2027.jpg` — NEVER SETTLING and the face. Corner reads 2027.
- `built-different-2027.jpg` — BUILT DIFFERENT and the BD globe. The rule reads 2027. No EST.
- `the-journey-2027.jpg` — THE JOURNEY IS ENDLESS and the barbed-wire globe.
- `relent-serenity-2027.jpg` — RELENT, the prayer, `Created by: Lovejoy Visuals`, the globe, 2027.
- `its-a-standard-2027.jpg` — IT'S A STANDARD and the BD mark.
- `legacy-2027.jpg` — DISCIPLINE, PURPOSE, GROWTH, LEGACY, with star, wire, and globe.
- `discipline-2027.jpg` — sleeve symbols, year reads 2027.

Garment references are the hoodie, shirt, sweatpants, and shorts files in that same folder. The eclipse poster `never-settling-eclipse.jpg` still has the small `24`.

Those Nov 30 preview servers were closed then, and they were closed again with the Dec 6 save.
