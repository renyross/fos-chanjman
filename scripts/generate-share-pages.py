"""Generate the static previews that messaging apps read without JavaScript."""

from html import escape, unescape
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_ROOT = "https://renyross.github.io/fos-chanjman/"
BRAND = "Fòs Chanjman Nasyonal"
SOURCE = (ROOT / "index.html").read_text(encoding="utf-8")
DEFAULT_IMAGE = unescape(re.search(r'<meta property="og:image" content="([^"]+)"', SOURCE)[1])
TRANSLATIONS = json.loads(SOURCE.split("new Map(Object.entries(", 1)[1].split("));", 1)[0])
LANGUAGES = ("ht", "en", "es")
PREVIEW_COPY = {
    "fr": ("Consultez « {title} » sur le site de {brand}.",
           "Consultez la fiche de {name}, candidat au poste de {office} pour {brand}.", "Ouvrir la page"),
    "ht": ("Gade « {title} » sou sit {brand} la.",
           "Gade pwofil {name}, kandida pou pòs {office} pou {brand}.", "Louvri paj la"),
    "en": ("Explore “{title}” on the {brand} website.",
           "View the profile of {name}, a {brand} candidate for {office}.", "Open the page"),
    "es": ("Consulta «{title}» en el sitio de {brand}.",
           "Consulta el perfil de {name}, candidato al cargo de {office} por {brand}.", "Abrir la página"),
}


def translate(text, language):
    if language == "fr" or text in {"ASEC", "CASEC"}:
        return text
    return TRANSLATIONS[text][LANGUAGES.index(language)]


def preview_path(route, language):
    prefix = f"{language}/" if language != "fr" else ""
    return f"partage/{prefix}{route}/"


def candidate_slug(name):
    normalized = unicodedata.normalize("NFD", name)
    lower = "".join(char for char in normalized if not unicodedata.combining(char)).lower()
    return re.sub(r"[^a-z0-9]+", "-", lower).strip("-")


def render_preview(path, title, description, params, language, image=DEFAULT_IMAGE):
    public_url = PUBLIC_ROOT + path
    relative_root = "../" * len(path.strip("/").split("/"))
    destination = relative_root + "?" + urlencode(params)
    page = f'''<!doctype html>
<html lang="{language}">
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
    <a id="open-shared-page" href="{escape(destination)}">{PREVIEW_COPY[language][2]}</a>
  </main>
</body>
</html>
'''
    file = ROOT / path / "index.html"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(page, encoding="utf-8")


templates = re.findall(r'<template id="fcn-subpage-([a-z0-9-]+)" data-title="([^"]+)">', SOURCE)
for slug, raw_title in templates:
    for language in ("fr", *LANGUAGES):
        title = translate(unescape(raw_title), language)
        description = PREVIEW_COPY[language][0].format(title=title, brand=BRAND)
        params = {"page": slug}
        if language != "fr":
            params["lang"] = language
        render_preview(preview_path(slug, language), f"{title} | FCN", description, params, language)

directory = SOURCE.split('<table class="fcn-candidates-table" hidden>', 1)[1].split("</table>", 1)[0]
candidates = {}
for raw_name, raw_office in re.findall(r'<th scope="row">([^<]+)</th><td>[^<]+</td><td>([^<]+)</td>', directory):
    name, office = unescape(raw_name), unescape(raw_office)
    candidates.setdefault(candidate_slug(name), (name, office))
images = {"jean-ernest-muscadin": PUBLIC_ROOT + "assets/fcn/jean-ernest-muscadin.jpg"}
for slug, (name, office) in candidates.items():
    for language in ("fr", *LANGUAGES):
        localized_office = translate(office, language)
        description = PREVIEW_COPY[language][1].format(name=name, office=localized_office, brand=BRAND)
        params = {"page": "candidat", "candidat": slug}
        if language != "fr":
            params["lang"] = language
        render_preview(
            preview_path(f"candidat/{slug}", language),
            f"{name} — {localized_office} | FCN",
            description,
            params,
            language,
            images.get(slug, DEFAULT_IMAGE),
        )
print(f"{len(templates)} pages et {len(candidates)} profils avec aperçu dans quatre langues.")
