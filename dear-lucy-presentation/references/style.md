# House style

The default look for PowerPoint decks (.pptx, which Keynote can also open),
unless the user or customer supplies another template. Markdown decks
(Vomit, Marp) do not use this style; they keep their default theme.

Read from a style showcase deck the user keeps outside this repo
(12 slides, 16:9, PowerPoint for Mac): colours and fonts from its OOXML
theme, sizes and positions from its slide XML, appearance from its PDF.

## Palette

| Name            | Hex       | Use                                   |
|-----------------|-----------|---------------------------------------|
| Primary blue    | `#2E4A7D` | Titles, banners, title and section slides |
| Supporting blue | `#5B82BC` | Process blocks and arrows             |
| Teal            | `#52868F` | Alternate categories                  |
| Ink navy        | `#1F2A44` | Body text, code panels                |
| Pale blue       | `#EEF2F8` | Content cards, table rows             |
| White           | `#FFFFFF` | Content slide background              |
| Muted gray      | `#6B7280` | Footer, captions, source notes        |
| Amber           | `#E3A33B` | Emphasis; top label on blue slides    |
| Red             | `#C0504D` | One specific issue or limitation      |
| Warm tint       | `#FBF1DD` | "Attention" callout background        |
| Mint tint       | `#F3FAF8` | Light alternate background            |

## Type

Calibri throughout, Courier New for code. Bold headings, regular body.

| Element             | Size     | Weight, colour               |
|---------------------|----------|------------------------------|
| Title slide title   | 44 pt    | Bold, white on primary blue  |
| Section title       | 40 pt    | Bold, white on primary blue  |
| Content slide title | 32 pt    | Bold, primary blue           |
| Card heading        | 17-18 pt | Bold, primary blue           |
| Body                | 14-16 pt | Regular, ink navy            |
| Code                | 14 pt    | Courier New, white on navy   |
| Caption, footer     | 10-11 pt | Regular, muted gray          |

Bullets: real list formatting, round bullets, hanging indent 0.375 in,
4 pt after each paragraph, text boxes without inner padding.

## Layout

- 16:9 (13.33 x 7.5 in). Left margin about 0.7 in. Title at the top left,
  content starts about 1.6 in from the top, left aligned.
- Every slide: a small bold uppercase label top right (primary blue, amber
  on blue slides), a footer bottom left, a two-digit page number bottom
  right.
- Title and section slides: primary blue background, white title, a pale
  subtitle, generous empty space.
- Content slides: white background. Patterns: title with bullets, title
  with short paragraphs, three equal cards (coloured header block over a
  pale card), process blocks with arrows (supporting blue, primary blue,
  teal), a full-width primary blue banner for the takeaway, callouts
  (warm tint "Attention", pale blue "Exception" with a red heading), and a
  navy code panel with a caption column.
- No logos, images or photos.

Tables: the showcase has none. Inferred from the palette: header row
primary blue with white bold text, body rows pale blue, white cell borders.

## .pptx

Build through the `pptx` skill. If the user supplies the showcase deck or
another template, build on it as that skill describes; otherwise apply this
reference with pptxgenjs:

- Palette and sizes as above. Calibri and Courier New are on the pptx
  skill's safe-font list, so its overflow QA is trustworthy.
- The showcase slides all sit on the Blank layout with drawn text boxes.
  Duplicate the matching showcase slide (title, section, bullets,
  paragraphs, cards, process, callouts, code) and replace its text; do not
  add slides from the placeholder layouts.
- Keep the label, footer and page number on every slide.
