"""Generate the static previews that messaging apps read without JavaScript."""

from html import escape, unescape
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_ROOT = "https://renyross.github.io/fos-chanjman/"
BRAND = "Fòs Chanjman Nasyonal"
SOURCE = (ROOT / "index.html").read_text(encoding="utf-8")
DEFAULT_IMAGE = unescape(re.search(r'<meta property="og:image" content="([^"]+)"', SOURCE)[1])
TRANSLATIONS = json.loads(SOURCE.split("new Map(Object.entries(", 1)[1].split("));", 1)[0])
LANGUAGES = ("ht", "en", "es")
LEGACY_ALIASES = "--legacy-aliases" in sys.argv
HOME_PREVIEWS = {"fr": "francais", "ht": "kreyol", "en": "english", "es": "espanol"}
ROUTE_DESCRIPTIONS = json.loads((ROOT / "scripts/seo-descriptions.json").read_text(encoding="utf-8"))
SHORT_TITLES = {
    "reflexion-societale-le-comportement-de-lhomme-politique-haitien-face-a-la-population": (
        "Les responsables politiques et le peuple haïtien", "Dirijan politik yo ak pèp ayisyen an",
        "Haitian politicians and the public", "Los políticos y el pueblo haitiano",
    ),
    "vertieres-pour-moi-est-une-memoire-pour-tous-une-inspiration-pour-demain": (
        "Vertières, mémoire et inspiration", "Vètyè, memwa ak enspirasyon",
        "Vertières, memory and inspiration", "Vertières, memoria e inspiración",
    ),
    "retourner-dans-les-ruines-manipulation-ou-strategie": (
        "Retour aux ruines : manipulation ou stratégie ?", "Retounen nan dekonm yo: manipilasyon oswa estrateji?",
        "Back to the ruins: manipulation or strategy?", "Volver a las ruinas: ¿manipulación o estrategia?",
    ),
    "haiti-sous-tutelle-deguisee-lheure-de-la-reappropriation-nationale": (
        "Haïti sous tutelle : la souveraineté en question", "Ayiti anba titèl: kesyon souverènte a",
        "Haiti under trusteeship: a question of sovereignty", "Haití bajo tutela: la soberanía en cuestión",
    ),
    "234-ans-du-bwa-kay-iman-lheritage-qui-nous-oblige": (
        "Bwa Kay Iman : 234 ans d’héritage", "Bwa Kay Iman: 234 lane eritaj",
        "Bwa Kay Iman: 234 years of legacy", "Bwa Kay Iman: 234 años de legado",
    ),
    "nos-sympathies-a-un-membre-du-parti-et-grand-entrepreneur-de-montreal": (
        "Hommage à un membre du FCN à Montréal", "Omaj pou yon manm FCN Monreyal",
        "A tribute to an FCN member in Montréal", "Homenaje a un miembro del FCN en Montreal",
    ),
    "hopital-de-mirebalais-pille-symptome-d-un-etat-a-bout-de-souffle": (
        "Le pillage de l’hôpital de Mirebalais", "Piyaj lopital Mibalè a",
        "The looting of Mirebalais Hospital", "El saqueo del hospital de Mirebalais",
    ),
    "jeune-diplome-et-chomeur-une-equation-haitienne-insoutenable": (
        "Le chômage des jeunes diplômés en Haïti", "Chomaj jèn diplome yo ann Ayiti",
        "Unemployment among young graduates in Haiti", "Desempleo de jóvenes titulados en Haití",
    ),
    "un-cep-face-a-la-candidature-de-jean-ernest-muscadin": (
        "Jean Ernest Muscadin : sa candidature face au CEP", "Kandidati Jean Ernest Muscadin devan KEP la",
        "Jean Ernest Muscadin’s candidacy and the CEP", "La candidatura de Jean Ernest Muscadin ante el CEP",
    ),
}
PREVIEW_COPY = {
    "fr": ("{name} se présente au poste de {office} pour {place} sous la bannière du {brand}. Consultez sa fiche de candidature.", "Ouvrir la page"),
    "ht": ("{name} kandida pou pòs {office} pou {place} anba banyè {brand}. Gade fich kandidati a.", "Louvri paj la"),
    "en": ("{name} is running for {office} in {place} with {brand}. View the candidate’s profile in the FCN directory.", "Open the page"),
    "es": ("{name} se presenta al cargo de {office} por {place} con {brand}. Consulta su perfil en el directorio del FCN.", "Abrir la página"),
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


def render_preview(path, title, description, params, language, image=DEFAULT_IMAGE, *, canonical=None):
    public_url = PUBLIC_ROOT + (canonical or path)
    relative_root = "../" * len(path.strip("/").split("/"))
    destination = relative_root + ("?" + urlencode(params) if params else "")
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
    <a id="open-shared-page" href="{escape(destination)}">{PREVIEW_COPY[language][1]}</a>
  </main>
</body>
</html>
'''
    file = ROOT / path / "index.html"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(page, encoding="utf-8")


if LEGACY_ALIASES:
    for language, home in HOME_PREVIEWS.items():
        localized_home = (ROOT / home / "index.html").read_text(encoding="utf-8")
        title = unescape(re.search(r"<title>(.*?)</title>", localized_home)[1])
        description = unescape(re.search(r'<meta name="description" content="([^"]+)"', localized_home)[1])
        image = unescape(re.search(r'<meta property="og:image" content="([^"]+)"', localized_home)[1])
        params = {"lang": language} if language != "fr" else {}
        for path in (f"{language}/", f"{language}/accueil/"):
            render_preview(path, title, description, params, language, image, canonical=f"{home}/")


templates = re.findall(r'<template id="fcn-subpage-([a-z0-9-]+)" data-title="([^"]+)">', SOURCE)
for slug, raw_title in templates:
    for language in ("fr", *LANGUAGES):
        if slug in SHORT_TITLES:
            title = SHORT_TITLES[slug][("fr", *LANGUAGES).index(language)]
        else:
            title = translate(unescape(raw_title), language)
        description = ROUTE_DESCRIPTIONS[slug][language]
        params = {"page": slug}
        if language != "fr":
            params["lang"] = language
        share_path = preview_path(slug, language)
        render_preview(share_path, f"{title} | FCN", description, params, language)
        if LEGACY_ALIASES:
            aliases = (slug, "editorial") if slug == "blog" else (slug,)
            for alias in aliases:
                render_preview(f"{language}/{alias}/", f"{title} | FCN", description, params, language, canonical=share_path)

directory = SOURCE.split('<table class="fcn-candidates-table" hidden>', 1)[1].split("</table>", 1)[0]
candidates = {}
candidate_rows = re.findall(
    r'<th scope="row">([^<]+)</th><td>[^<]+</td><td>([^<]+)</td><td>[^<]+</td><td>([^<]+)',
    directory,
)
for raw_name, raw_office, raw_place in candidate_rows:
    name, office, place = map(unescape, (raw_name, raw_office, raw_place))
    candidates.setdefault(candidate_slug(name), (name, office, place))
images = {"jean-ernest-muscadin": PUBLIC_ROOT + "assets/fcn/jean-ernest-muscadin.jpg"}
for slug, (name, office, place) in candidates.items():
    for language in ("fr", *LANGUAGES):
        localized_office = translate(office, language)
        labels = TRANSLATIONS.get(place)
        localized_place = labels[LANGUAGES.index(language)] if language != "fr" and labels else place
        copy = PREVIEW_COPY[language][0]
        description = copy.format(name=name, office=localized_office, place=localized_place, brand=BRAND)
        if len(description) > 160:
            description = copy.format(name=name, office=localized_office, place=localized_place, brand="FCN")
        if len(description) > 160:
            description = description.rsplit(". ", 1)[0] + "."
        title = f"{name} — {localized_office} | FCN"
        params = {"page": "candidat", "candidat": slug}
        if language != "fr":
            params["lang"] = language
        render_preview(
            preview_path(f"candidat/{slug}", language),
            title,
            description,
            params,
            language,
            images.get(slug, DEFAULT_IMAGE),
        )
print(f"{len(templates)} pages et {len(candidates)} profils avec aperçu dans quatre langues.")
