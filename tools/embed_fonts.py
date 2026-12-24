"""Subset the Carlito fonts and write them as Blood byte strings (src/fontdata.blood)."""
import io, pathlib
from fontTools import subset
root = pathlib.Path(__file__).parent.parent
out = ["/// Carlito (SIL OFL 1.1), subset by tools/embed_fonts.py. Generated: do not edit.", "namespace fontdata", ""]
keep = "U+0020-024F,U+0370-03FF,U+02C6-02DD,U+0400-045F,U+2010-2027,U+2030-203A,U+20A0-20BF,U+2122,U+2190-2193,U+2200-2265,U+25A0-25CF,U+2713"
for name in ["Regular", "Bold", "Italic", "BoldItalic"]:
    o = subset.Options(hinting=False, layout_features=[], name_IDs=[], notdef_outline=True)
    f = subset.load_font(str(root / f"fonts/Carlito-{name}.ttf"), o)
    s = subset.Subsetter(o); s.populate(unicodes=subset.parse_unicodes(keep)); s.subset(f)
    for t in ("OS/2", "post", "name", "GDEF", "GPOS", "GSUB", "kern"):
        if t in f: del f[t]
    b = io.BytesIO(); f.save(b, reorderTables=None); d = b.getvalue()
    out.append(f'pub const {name.upper()}: [u8; {len(d)}] = b"' + "".join(f"\\x{c:02x}" for c in d) + '"')
    print(name, len(d))
(root / "src/fontdata.blood").write_text("\n".join(out) + "\n")
