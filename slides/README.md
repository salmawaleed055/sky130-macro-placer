# Slides

The presentation for the project: 24 slides on the problem, Marina's quadratic seed, Salma's packing and annealing engine, Reports 1 to 3, the results against the bound, and the alternatives study.

Open `index.html` in a browser. It needs no server; without internet it falls back to the system fonts.

| Key | Action |
|---|---|
| → ↓ Space, or click the right of the slide | Next slide |
| ← ↑, or click the left third | Previous slide |
| Home / End | First / last slide |
| N | Speaker notes |
| F | Full screen |

`index.html#7` opens slide 7. Printing to PDF gives one slide per page at 1920 × 1080.

## Files

| File | Purpose |
|---|---|
| `index.html` | the built deck |
| `src/deck.json` | slide order and sections |
| `src/deck.css` | the shared slide styles |
| `src/slides/*.html` | one slide each, speaker notes in its `<aside>` |
| `images/` | floorplan pictures of d4 and the background curves |
| `build.py` | rebuilds `index.html` from `src/` |

After editing anything in `src/`, rebuild from the repository root:

```bash
python3 slides/build.py
```
