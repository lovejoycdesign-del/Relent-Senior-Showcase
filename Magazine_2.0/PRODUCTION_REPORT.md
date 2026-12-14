# RELENT Magazine 2.0 — Production Report

**Status:** Build complete (12-page saddle-stitch issue)  
**Date:** 2026-12-13 (America/New_York)  
**Original magazine:** Preserved untouched in `RELENT Magazine — Final/`

---

## Deliverables

| File | Location |
|------|----------|
| Editable InDesign | `Magazine_2.0/RELENT_Magazine_2.0.indd` |
| IDML interchange | `Magazine_2.0/RELENT_Magazine_2.0.idml` |
| Screen / review PDF | `Magazine_2.0/Magazine_2.0.pdf` |
| Print PDF | `Magazine_2.0/Magazine_2.0_Print.pdf` |
| Per-page JPEGs (`*_2.0.jpg`) | `Magazine_2.0/Pages/` |
| Linked artwork | `Magazine_2.0/Assets/` |
| Build script | `Magazine_2.0/Source/Build_Magazine_2.jsx` |
| Package folder | `Magazine_2.0/Package/` (when packaging succeeds) |

---

## Page sequence (12 pages — divisible by 4 for saddle-stitch)

| Physical | Design label | File |
|----------|--------------|------|
| 1 | Cover | `Cover_2.0.jpg` |
| 2 | Contents | `Contents_2.0.jpg` |
| 3 | 02 The Meaning | `Page_02_The_Meaning_2.0.jpg` |
| 4 | 03 The Philosophy | `Page_03_The_Philosophy_2.0.jpg` |
| 5 | 04 The Collection | `Page_04_The_Collection_2.0.jpg` |
| 6 | 05 The Artwork | `Page_05_The_Artwork_2.0.jpg` |
| 7 | 06 The Visual Language | `Page_06_The_Visual_Language_2.0.jpg` |
| 8 | 07 The Creator | `Page_07_The_Creator_2.0.jpg` |
| 9 | 08 Senior Showcase | `Page_08_Senior_Showcase_2.0.jpg` |
| 10 | Colophon | `Page_10_Colophon_2.0.jpg` |
| 11 | Inside Back | `Page_11_Inside_Back_2.0.jpg` |
| 12 | 09 Back Cover | `Page_09_Back_Cover_2.0.jpg` |

**Binding:** Saddle-stitch (no square spine).  
**Trim:** 8.5 × 11 in (612 × 792 pt).  
**Bleed:** 0.125 in (9 pt) all sides.

---

## Design system

- **Palette:** Black `#000000`, Cream `#E8DDC5`, Deep Red `#8E2929`, Warm Ivory `#F5F2EA`, Muted Sand `#C8B99B`, Near Black `#080808`
- **Type:** Bebas Neue (display), Franklin Gothic Demi (labels), Georgia / Georgia Italic (body, decks, prayer, dictionary)
- **Identity:** Black field, cream voice, red only for emphasis

---

## Research / accuracy notes

- **Dictionary:** Merriam-Webster–aligned definitions for RELENTLESS and RELENT; synonyms listed separately from contextual keywords.
- **Serenity Prayer:** Exact wording without Amen. Attribution to Reinhold Niebuhr presented with historical caution (Yale / Fred Shapiro; AA SMF-129). Disputed AA arrival details not stated as fact.
- **Bowie State / VCDMA:** B.S. Visual Communication and Digital Media Arts, Digital Media Arts concentration — program language aligned to bowiestate.edu description; no invented credentials.
- **Exhibition:** Spring 2027, 5:00 PM, 14000 Jericho Park Rd, Bowie, MD 20715 — as established in project materials. No invented ISBN/ISSN.

---

## Artwork policy

All plated imagery is from the RELENT Senior Showcase archive and 24×36 poster previews / clothing finals. No stock substitutes. Shirt mockups on third-party templates are named in copy, not plated as finished product photography.

---

## QC checklist (post-build)

- [x] Zero text overflows (`OVERFLOWS 0` in `build-log.txt`)
- [x] Fonts resolved (Bebas Neue, Franklin Gothic Demi, Georgia, Georgia Italic)
- [x] INDD + IDML + Magazine_2.0.pdf + Print PDF exported
- [x] Individual `_2.0` page JPEGs exported
- [x] Original `RELENT Magazine — Final` not modified by this build
- [x] Back cover barcode area present without invented ISBN
- [x] Front/back covers share black/cream/red identity

---

## Open items for printer handoff

1. Confirm final commercial printer template (if different from 8.5×11 + 0.125 bleed).
2. Soft poster preview JPEGs (~1600px) are used for layout; for press, relink to 24×36 Print PDFs or higher-resolution plates when available.
3. No ISBN assigned — barcode remains a design area until a real identifier exists.
4. If perfect binding is later preferred, obtain spine width from the printer before redesigning covers.
