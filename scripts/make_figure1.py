"""Figure 1. SAURUS-CLI architecture and workflow (600 dpi), autofit edition.

Panel A: three distribution channels deliver the same code and bundled data.
Panel B: six-tier data-directory search, in shipped priority order.
Panel C: filters applied in sequence, export to the seven shipped formats.

v0.4.1 changes (reviewer R3, minor remark 1):
  * Panel B top block ("SAURUS-CLI invoked") re-centered onto the same
    axis as the six tier boxes and the "Master TSV located" block
    (x = 16..76, centre 46; was x = 18..82, centre 50)
  * Panel B connector arrow from tier 6 to "Master TSV located" redrawn
    so it starts at the bottom edge of tier 6 (was floating ~5 data units
    below the tier stack, i.e. visually broken)

Run:  python3 make_figure1.py   ->   Figure1_SAURUS-CLI_architecture_600dpi.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

DARK = "#1f4e79"; MID = "#2e75b6"; LIGHT = "#dbe9f5"
GREEN = "#538135"; GREENL = "#e2efda"; GREY = "#595959"
GOLD = "#8a6d00"; GOLDL = "#fff2cc"; MONO = "DejaVu Sans Mono"

fig, ax = plt.subplots(figsize=(7.5, 10.8))
ax.set_xlim(0, 100); ax.set_ylim(0, 144); ax.axis("off")
RENDERER = None

def data_width(obj):
    global RENDERER
    if RENDERER is None:
        fig.canvas.draw()
        RENDERER = fig.canvas.get_renderer()
    bb = obj.get_window_extent(renderer=RENDERER)
    inv = ax.transData.inverted()
    return inv.transform((bb.x1, bb.y1))[0] - inv.transform((bb.x0, bb.y0))[0]

def fit_text(x, y, t, max_w, fs, **kw):
    """Place text, shrinking fontsize until it fits max_w data units."""
    while fs > 3.0:
        obj = ax.text(x, y, t, fontsize=fs, **kw)
        if data_width(obj) <= max_w:
            return obj
        obj.remove()
        fs -= 0.25
    return ax.text(x, y, t, fontsize=fs, **kw)

def box(x, y, w, h, lines, fc=LIGHT, ec=DARK, tc="#1a1a1a", fs=8,
        bold_first=False, mono=False, sub_fs=None, pad=1.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
        boxstyle="round,pad=0.35,rounding_size=1.1", fc=fc, ec=ec, lw=1.2))
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    max_w = w - pad
    for i, t in enumerate(lines):
        yy = y + h * (1 - (i + 0.5) / n)
        f = fs if (i == 0 or sub_fs is None) else sub_fs
        wt = "bold" if (bold_first and i == 0) else "normal"
        fam = MONO if (mono or (bold_first and i > 0 and
              t.startswith(("<", "$", "~", ".", "XDG")))) else "DejaVu Sans"
        fit_text(x + w / 2, yy, t, max_w, f, ha="center", va="center",
                 color=tc, fontweight=wt, family=fam)

def arrow(x1, y1, x2, y2, color=GREY, lw=1.4):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
        mutation_scale=11, color=color, lw=lw, shrinkA=1, shrinkB=1))

# ================= PANEL A (y 98-144) =================
ax.text(1.5, 141.5, "A", fontsize=15, fontweight="bold", color=DARK)
box(16, 132.5, 68, 7,
    ["SAURUS-CLI v0.4.1 release",
     "same code + bundled data (data release v1.1.0: 16 files + DATA_VERSION)"],
    fc=DARK, tc="white", fs=8.6, bold_first=True)

for cx, name in ((6, "pip"), (38, "conda"), (70, "Docker")):
    box(cx, 116.5, 24, 6, name, fc=MID, tc="white", fs=9.5, bold_first=True)
    arrow(50, 132.1, cx + 12, 123.0)
    box(cx, 109.5, 24, 5.5, {"pip": "Python environment",
                             "conda": "Conda environment",
                             "Docker": "Container image"}[name], fs=7.6)
    arrow(cx + 12, 116.1, cx + 12, 115.4)
loc = {"pip": "<sys.prefix>/share/saurus/data",
       "conda": "$CONDA_PREFIX/share/saurus/data",
       "Docker": "/usr/local/share/saurus/data"}
for cx, name in ((6, "pip"), (38, "conda"), (70, "Docker")):
    box(cx, 102.5, 24, 5.5, loc[name], fc=GOLDL, ec=GOLD, fs=6.6, mono=True)
    arrow(cx + 12, 109.1, cx + 12, 108.4)
ax.text(50, 99.0, "Channels differ only in install location", ha="center",
        fontsize=7.6, style="italic", color=GREY)

# ================= PANEL B (y 30-96) =================
ax.text(1.5, 93.5, "B", fontsize=15, fontweight="bold", color=DARK)
box(16, 86.5, 60, 6,
    ["SAURUS-CLI invoked", "data directory resolved at every invocation"],
    fc=DARK, tc="white", fs=8.4, bold_first=True)

tiers = [
    ("1   --data-dir", "command-line argument (highest priority)"),
    ("2   $SAURUS_DATA_DIR", "environment variable"),
    ("3   XDG user data directory",
     "$XDG_DATA_HOME/saurus (Linux)",
     "~/Library/Application Support/saurus (macOS)"),
    ("4   ~/.saurus/data", "legacy user path"),
    ("5   ./data", "source checkouts"),
    ("6   <sys.prefix>/share/saurus/data", "bundled install location (lowest priority)"),
]
ty = 79.0
for i, lines in enumerate(tiers):
    box(16, ty, 60, 6.0, list(lines), fs=7.8, sub_fs=5.9, bold_first=True,
        fc="#eaf1f9" if i % 2 == 0 else "#f6f9fc")
    if i < 5:
        arrow(46, ty - 0.15, 46, ty - 1.05, color=MID)
    ty -= 7.0

ax.add_patch(FancyArrowPatch((11.5, 81.5), (11.5, 42.0), arrowstyle="-|>",
    mutation_scale=11, color=GREY, lw=1.3))
ax.text(9.6, 61.5, "priority  high to low", rotation=90, ha="center",
        va="center", fontsize=6.8, color=GREY)
box(22, 30.5, 48, 5.4, ["Master TSV located",
    "the first directory containing a master TSV is used"],
    fc=MID, tc="white", fs=8.2, bold_first=True)
# R3 fix: connector now runs from the bottom edge of tier 6 (y = 44.0,
# visual edge ~43.65 with box pad) down to the top of the Master TSV
# block (y = 35.9, visual edge ~36.25); previously it started at y = 38.7,
# detached from the tier stack.
arrow(46, 43.5, 46, 36.4, color=MID)

# ================= PANEL C (y 0-27) =================
ax.text(1.5, 24.6, "C", fontsize=15, fontweight="bold", color=DARK)
box(3, 5.5, 21, 14, ["Master TSV", "134,273 rows", "20 columns"],
    fc="#eaf1f9", fs=8.0, bold_first=True)
box(28.5, 5.5, 33, 14,
    ["Filters applied in sequence", "Filter 1 → Filter 2 → … → Filter n",
     "row counts traceable with --debug"],
    fc=GREENL, ec=GREEN, fs=7.6, sub_fs=6.4, bold_first=True)
box(66, 2.5, 32, 20.5,
    ["Export (one or more of seven formats)",
     "assembly accession",
     "TSV",
     "CSV",
     "JSON",
     "SRA run",
     "BioSample",
     "BioProject"],
    fc="#fffdf3", ec=GREEN, fs=7.4, sub_fs=6.9, bold_first=True)
arrow(24.6, 12.5, 27.9, 12.5)
arrow(62.1, 12.5, 65.4, 12.5)

fig.savefig("Figure1_SAURUS-CLI_architecture_600dpi.png", dpi=600,
            bbox_inches="tight", pad_inches=0.15, facecolor="white")
print("saved Figure1_SAURUS-CLI_architecture_600dpi.png")