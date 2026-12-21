"""Resolve reads the transform() signature as text, before the preprocessor runs:
a macro in the parameter list counts as one argument and the DCTL fails with
"Transform DCTL function has wrong number of arguments". So DCTL files get the
texture parameters written out in full; only the Fuse build keeps the macros."""
import re
import sys
from pathlib import Path

PARAMS = "__TEXTURE__ p_TexR, __TEXTURE__ p_TexG, __TEXTURE__ p_TexB"
ARGS = "p_TexR, p_TexG, p_TexB"
SIGNATURE = re.compile(r"^__DEVICE__ float[34] transform\((.*)\)\s*$", re.M)


def expand(text):
    text = re.sub(r"^#define G_TEXPARAMS .*\n", "", text, flags=re.M)
    text = re.sub(r"^#define G_TEXARGS .*\n", "", text, flags=re.M)
    text = text.replace("G_TEXPARAMS", PARAMS).replace("G_TEXARGS", ARGS)
    check(text)
    return text


def check(text):
    """The entry point must be one of the four signatures the DCTL manual lists."""
    m = SIGNATURE.findall(text)
    assert len(m) == 1, "exactly one transform() expected"
    args = [a.strip() for a in m[0].split(",")]
    assert args[:4] == ["int p_Width", "int p_Height", "int p_X", "int p_Y"], args
    assert len(args) in (7, 8), f"{len(args)} arguments"
    assert all(re.fullmatch(r"(float|__TEXTURE__) p_\w+", a) for a in args[4:]), args
    assert "G_TEXPARAMS" not in text and "G_TEXARGS" not in text


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        for f in sorted(Path(folder).glob("*.dctl")):
            f.write_text(expand(f.read_text(encoding="ascii")), encoding="ascii", newline="\n")
            print("fixed", f.name)
