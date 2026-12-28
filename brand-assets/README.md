# Profibuis brand assets

## logo/
| File | Use |
| --- | --- |
| `profibuis-mark.svg` / `-512.png` / `-192.png` / `-64.png` | Primary mark (app icon, social avatar, PWA icon) |
| `profibuis-mark-on-indigo.svg` | Mark on indigo backgrounds |
| `profibuis-mark-on-dark.svg` / `-512.png` | Mark on dark backgrounds |
| `profibuis-mark-one-colour.svg` / `-512.png` | Single colour: stamps, faxes, PDF watermarks |
| `profibuis-lockup-light.svg` / `-dark.svg` | Mark + wordmark for headers, letterheads, slides |
| `profibuis-favicon.svg` | Browser tab icon (also live in the app as `frontend/src/app/icon.svg`) |

The lockup SVGs set the wordmark in Plus Jakarta Sans ExtraBold. For print, open them in a design tool
with that font installed and convert the text to outlines before sending to a printer.

Rules: keep clear space equal to the mint dot around the mark; minimum size 16 px (the dot is dropped
below 20 px); never recolour the stroke, stretch the tile, or add effects.

Colours: Indigo #4F46E5 (actions) · Mint #6EE7B7 (next step) · Slate #0F172A (text) ·
Alabaster #FAFAFC (canvas) · Emerald #059669 (success).

## design-source/
The dashboard, logo sheet and templates designs. They open in the Claude design canvas they were made in;
`Main.dc.html` is the clickable action-queue dashboard used as the reference for the workspace UI.
