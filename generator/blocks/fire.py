"""A flat, three-layer cartoon flame that flickers, with loose sparks."""

# Drawn in a 200 x 240 box, standing on (100, 236).
OUTER = ("M100 236C52 236 24 208 26 170C27 146 38 132 42 108C48 118 52 130 62 132"
         "C58 96 70 80 88 62C104 46 108 26 98 6C132 22 144 52 138 86C146 88 154 80 154 66"
         "C170 86 178 108 172 132C178 132 184 126 186 118C196 140 190 158 182 170"
         "C182 210 148 236 100 236Z")
MIDDLE = ("M100 234C72 234 52 216 54 188C55 166 70 156 72 134C80 142 82 152 90 154"
          "C84 122 100 104 122 86C116 112 132 126 142 146C146 146 152 142 154 134"
          "C164 152 160 168 154 176C154 212 132 234 100 234Z")
INNER = ("M101 232C82 232 70 220 72 202C74 182 98 174 104 146C118 160 108 178 120 186"
         "C124 188 130 184 130 178C140 192 138 200 134 208C130 223 119 232 101 232Z")
SPARKS = ("M60 74C46 62 46 46 52 34C54 48 72 56 68 72C66 76 62 76 60 74Z",
          "M164 48C160 34 168 24 178 16C174 30 186 40 176 52C172 56 166 54 164 48Z")

STYLE = """<style>
  .fl{transform-box:fill-box;transform-origin:50% 100%;animation:fl 1.1s ease-in-out infinite}
  .sp{animation:sp 1.8s ease-in infinite}
  @keyframes fl{0%,100%{transform:none}30%{transform:scale(.97,1.05) skewX(-2deg)}65%{transform:scale(1.02,.96) skewX(2deg)}}
  @keyframes sp{0%{opacity:0;transform:translateY(14px)}25%,60%{opacity:1}100%{opacity:0;transform:translateY(-16px)}}
  @media (prefers-reduced-motion:reduce){.fl,.sp{animation:none}}
</style>"""


def flame(x, y, scale, dark):
    """The flame with its box's top-left corner at (x, y)."""
    top, low, middle, inner = (("#2563EB", "#3B82F6", "#60A5FA", "#DBEAFE") if dark
                               else ("#1D4ED8", "#2563EB", "#60A5FA", "#BFDBFE"))
    layers = "".join(f'<path class="fl" style="animation-delay:{delay}s" fill="{fill}" d="{d}"/>'
                     for d, fill, delay in ((OUTER, "url(#fire)", 0), (MIDDLE, middle, -0.35), (INNER, inner, -0.7)))
    sparks = "".join(f'<path class="sp" style="animation-delay:{-i * 0.9}s" fill="{top}" d="{d}"/>'
                     for i, d in enumerate(SPARKS))
    return (f'{STYLE}<defs><linearGradient id="fire" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient></defs>'
            f'<g transform="translate({x} {y}) scale({scale})">{sparks}{layers}</g>')
