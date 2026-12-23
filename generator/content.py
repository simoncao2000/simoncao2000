"""Everything the profile says. Edit text here; nothing else needs to change.

Keep the README's alt text and links in step when you edit a project.
"""

LEETCODE_USER = "SimonCao2000"

# Spelled out in the hero heatmap. Only letters in blocks/hero.py GLYPHS work.
NAME = "Simon Cao"

TAGLINE = "Software Engineer -- Full-Stack Developer"

# `cat profile.txt` rows, in order. STATUS is printed last, with a green dot.
PROFILE = [
    ("now", "Software Development Intern, ShyftFi LLC"),
    ("focus", "Full-stack web development"),
    ("stack", "React, TypeScript, Next.js, Python"),
    ("education", "B.S. Computer Science, UW–Stout '26"),
]
STATUS = ("status", "Open to full-time roles")

HERO_ALT = (
    "Terminal. whoami prints the name Simon Cao drawn as a contribution heatmap, "
    "next to a Cancer symbol drawn as two tomoe; then: Software Engineer, full-stack web. "
    "Now: Software Development Intern, ShyftFi LLC. Focus: full-stack web development. "
    "Stack: React, TypeScript, Next.js, Python. "
    "Education: B.S. Computer Science, UW–Stout, 2026. Status: open to full-time roles."
)

# `git log` rows, newest first: (hash, date, message).
LOG = [
    ("a91f3c2", "Nov 2026", "feat: building TrangPDF, a PDF editor in the browser"),
    ("7be04d8", "Oct 2026", "feat: join ShyftFi LLC as a software development intern"),
    ("c5d217a", "May 2026", "release: B.S. Computer Science, UW–Stout (GPA 3.89)"),
    ("3f8a6b1", "Aug 2023", "ship: church website and CMS, used by staff to publish"),
    ("0d4e9f7", "2021", "init: diploma in Computer System Technology, VCC"),
]

TOOLS = ["TypeScript", "JavaScript", "Python", "Java", "Swift", "SQL", "React", "Next.js",
         "Tailwind CSS", "Odoo", "Bun", "Playwright", "AWS", "Firebase", "MongoDB", "Git"]

PROJECTS = [
    dict(slug="trangpdf", dir="TrangPDF", url="https://github.com/simoncao2000/TrangPDF-Editor",
         body="Client-side PDF editor with undo/redo, page tools and rendering in a Web Worker.",
         stack="react · typescript · pdfium · wasm"),
    dict(slug="manifest-editor-card", dir="manifest-editor", url="https://wilsont0554.github.io/ManifestEditor/",
         body="Browser editor for IIIF manifests and 3D scenes, built by a six-person capstone team.",
         stack="react · typescript · indexeddb"),
    dict(slug="church-site-card", dir="gishen-debre-kerbe", url="https://www.gishendebrekerbe.com",
         body="Church website with a CMS so staff publish news, events and videos themselves.",
         stack="next.js · typescript · sanity"),
    dict(slug="kintsugi-card", dir="kintsugi3d-builder", url="https://github.com/kaelie-tetzlaff/Kintsugi3DBuilder",
         body="Research software for 3D texture reconstruction at UW–Stout.",
         stack="java · javafx · maven"),
]

LINKS = [("linkedin", "LinkedIn", "https://www.linkedin.com/in/simon-cao-135122197/"),
         ("email", "Email", "mailto:caosonminh2000@gmail.com"),
         ("leetcode-link", "LeetCode", "https://leetcode.com/u/SimonCao2000/"),
         ("github", "GitHub", "https://github.com/simoncao2000")]

GITHUB_USER = "simoncao2000"
