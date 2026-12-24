"""Pack the glyphs of the first frames into src/glyphs.blood. Usage: embed_glyphs.py BINARY
Run it, and build again, after a change to the fonts, the icons or the ribbon."""
import pathlib, subprocess, sys
d = subprocess.run([sys.argv[1], "--glyphs"], capture_output=True, check=True).stdout
out = pathlib.Path(__file__).parent.parent / "src/glyphs.blood"
out.write_text("/// The glyphs of the first frames, made by tools/embed_glyphs.py. Generated: do not edit.\nnamespace glyphs\n\n"
               f'pub const READY: [u8; {len(d)}] = b"' + "".join(f"\\x{c:02x}" for c in d) + '"\n')
print(len(d))
