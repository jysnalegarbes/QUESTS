"""Build the series look as a 33-point .cube LUT (pure Python, no deps).

Look: cool blue night, warm practicals kept, soft deep shadows,
filmic highlight roll-off, restrained saturation, skin protected.
Tune the numbers in LOOK, re-run, and the LUT updates for every episode.

    python tools/make_lut.py            -> luts/series-look-v1.cube
    python tools/make_lut.py name 0.7   -> luts/name.cube at 70% strength
"""
import colorsys
import os
import sys

LOOK = {
    "black":      (0.018, 0.030, 0.048),  # where pure black lands: soft, blue-tinted
    "white":      0.955,                  # where pure white lands: no clipped digital white
    "contrast":   1.08,                   # mid-tone S-curve strength
    "pivot":      0.34,                   # S-curve pivot (luma)
    "shadow_tint": (-0.024, 0.006, 0.030),  # teal-blue push in shadows
    "high_tint":   (0.022, 0.010, -0.018),  # amber push in highlights (sodium lamps)
    "sat":        0.84,                   # overall saturation
    "skin_sat":   0.96,                   # saturation kept on skin hues
    "high_desat": 0.35,                   # extra desaturation toward white (not glossy)
}

N = 33


def clamp(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def s_curve(x, k, p):
    # smooth contrast around pivot p, monotonic for k in ~[1, 1.6]
    if x <= p:
        return p * (x / p) ** k if p > 0 else x
    return 1 - (1 - p) * ((1 - x) / (1 - p)) ** k


def grade(r, g, b, L):
    # 1. contrast on each channel (keeps hue reasonably)
    r, g, b = (s_curve(c, L["contrast"], L["pivot"]) for c in (r, g, b))
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b

    # 2. split tone
    ws = (1 - y) ** 2.2          # shadow weight
    wh = y ** 2.0                # highlight weight
    st, ht = L["shadow_tint"], L["high_tint"]
    r += st[0] * ws + ht[0] * wh
    g += st[1] * ws + ht[1] * wh
    b += st[2] * ws + ht[2] * wh
    r, g, b = clamp(r), clamp(g), clamp(b)

    # 3. saturation (skin protected, highlights calmer)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hue_deg = h * 360
    skin = max(0.0, 1 - abs(hue_deg - 28) / 22) if s > 0.08 else 0.0
    sat = L["sat"] + (L["skin_sat"] - L["sat"]) * skin
    sat *= 1 - L["high_desat"] * max(0.0, (l - 0.6) / 0.4) ** 1.5
    r, g, b = colorsys.hls_to_rgb(h, l, clamp(s * sat))

    # 4. black / white points (film-like soft floor and ceiling)
    bk, wt = L["black"], L["white"]
    return tuple(clamp(bk[i] + c * (wt - bk[i])) for i, c in enumerate((r, g, b)))


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "series-look-v1"
    mix = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    out = os.path.join(os.path.dirname(__file__), "..", "luts", name + ".cube")
    lines = [f'TITLE "{name}"', f"LUT_3D_SIZE {N}", "DOMAIN_MIN 0 0 0", "DOMAIN_MAX 1 1 1"]
    for bi in range(N):          # .cube order: red changes fastest
        for gi in range(N):
            for ri in range(N):
                src = (ri / (N - 1), gi / (N - 1), bi / (N - 1))
                dst = grade(*src, LOOK)
                o = [s + (d - s) * mix for s, d in zip(src, dst)]
                lines.append(f"{o[0]:.6f} {o[1]:.6f} {o[2]:.6f}")
    with open(out, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", os.path.normpath(out))


if __name__ == "__main__":
    main()
