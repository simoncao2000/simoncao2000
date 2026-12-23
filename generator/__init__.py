"""Generate the GitHub profile README artwork.

Run from the repository root:

    pip install -r generator/requirements.txt
    python -m generator

Layout:
    content.py       every piece of text on the profile (edit this one)
    palette.py       Catppuccin colours mapped to drawing roles
    fonts.py         Monaspace: which face does what, measuring, outlines
    svg.py           shared SVG drawing helpers
    leetcode_api.py  fetch LeetCode stats
    blocks/motion.py the one animation every card shares
    blocks/cards.py  desktop cards; phone.py has the phone versions
    __main__.py      writes every image to assets/<desktop|phone>/<theme>/
"""
