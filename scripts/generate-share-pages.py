"""Generate the static previews that messaging apps read without JavaScript."""

from html import escape, unescape
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_ROOT = "https://renyross.github.io/fos-chanjman/"
BRAND = "Fòs Chanjman Nasyonal"
SOURCE = (ROOT / "index.html").read_text(encoding="utf-8")
DEFAULT_IMAGE = re.search(r'<meta property="og:image" content="([^"]+)"', SOURCE)[1]


def candidate_slug(name):
    normalized = unicodedata.normalize("NFD", name)
    lower = "".join(char for char in normalized if not unicodedata.combining(char)).lower()
    return re.sub(r"[^a-z0-9]+", "-", lower).strip("-")


def render_preview(path, title, description, params, image=DEFAULT_IMAGE):
    public_url = PUBLIC_ROOT + path
    relative_root = "../" * len(path.strip("/").split("/"))
    destination = relative_root + "?" + urlencode(params)
    page = f'''<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{escape(public_url)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:url" content="{escape(public_url)}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:image" content="{escape(image)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(description)}">
  <meta name="twitter:image" content="{escape(image)}">
  <script src="{relative_root}partage/open.js" defer></script>
</head>
<body>
  <main>
    <h1>{escape(title)}</h1>
    <p>{escape(description)}</p>
    <a id="open-shared-page" href="{escape(destination)}">Ouvrir la page</a>
  </main>
</body>
</html>
'''
    file = ROOT / path / "index.html"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(page, encoding="utf-8")


templates = re.findall(r'<template id="fcn-subpage-([a-z0-9-]+)" data-title="([^"]+)">', SOURCE)
for slug, raw_title in templates:
    title = unescape(raw_title)
    description = f"Consultez « {title} » sur le site de {BRAND}."
    render_preview(f"partage/{slug}/", f"{title} | FCN", description, {"page": slug})

directory = SOURCE.split('<table class="fcn-candidates-table" hidden>', 1)[1].split("</table>", 1)[0]
candidates = {}
for raw_name, raw_office in re.findall(r'<th scope="row">([^<]+)</th><td>[^<]+</td><td>([^<]+)</td>', directory):
    name, office = unescape(raw_name), unescape(raw_office)
    candidates.setdefault(candidate_slug(name), (name, office))
for slug, (name, office) in candidates.items():
    images = {"jean-ernest-muscadin": PUBLIC_ROOT + "assets/fcn/jean-ernest-muscadin.jpg"}
    render_preview(
        f"partage/candidat/{slug}/",
        f"{name} — {office} | FCN",
        f"Consultez la fiche de {name}, candidat au poste de {office} pour {BRAND}.",
        {"page": "candidat", "candidat": slug},
        images.get(slug, DEFAULT_IMAGE),
    )
print(f"{len(templates)} pages et {len(candidates)} profils avec aperçu statique.")
