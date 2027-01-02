#!/usr/bin/env python3
"""IXIN OS — page de téléchargement et guides d'installation (GitHub Pages).

    tools/prepare-guides.py <site>        (paquet Python « markdown »)

Écrit <site>/index.html (quel appareil ? quel guide ? téléchargements) et <site>/guides/*.html à
partir de docs/*.md. À lancer après prepare-site-feed.py, qui copie les captures d'écran.
Adresse publique : https://hashcat-max.github.io/IXIN-GROUP/
"""
import html
import os
import re
import sys

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/hashcat-max/IXIN-GROUP"
PAGES = {
    "GUIDES.md": ("choisir", "Quel guide pour moi ?"),
    "INSTALLATION-WINDOWS.md": ("windows", "Depuis Windows, sans clé USB"),
    "INSTALLATION-CLE-USB.md": ("cle-usb", "Avec une clé USB"),
    "INSTALLATION-MACHINE-VIRTUELLE.md": ("machine-virtuelle", "Dans une fenêtre"),
    "INSTALLATION-CHROMEBOOK.md": ("chromebook", "Chromebook"),
    "INSTALLATION-TABLETTE-TELEPHONE.md": ("tablette-telephone", "Tablette et téléphone"),
    "MISES-A-JOUR.md": ("mises-a-jour", "Mises à jour"),
}
MENU = ["INSTALLATION-WINDOWS.md", "INSTALLATION-CLE-USB.md", "INSTALLATION-MACHINE-VIRTUELLE.md",
        "INSTALLATION-CHROMEBOOK.md", "INSTALLATION-TABLETTE-TELEPHONE.md"]

CSS = """
:root { color-scheme: dark; }
* { box-sizing: border-box; }
body { margin: 0; font: 17px/1.65 Inter, system-ui, sans-serif; background: #0b0c10; color: #e9ecef; }
header { border-bottom: 1px solid #1f232b; padding: 14px 20px; display: flex; flex-wrap: wrap; gap: 8px 20px; align-items: center; }
header img { width: 32px; height: 32px; vertical-align: middle; margin-right: 8px; }
header a { color: #b6bcc4; text-decoration: none; font-size: 15px; }
header a.logo { color: #fff; font-weight: 600; font-size: 18px; margin-right: auto; }
header a:hover, header a[aria-current] { color: #19f3a4; }
main { max-width: 860px; margin: 0 auto; padding: 24px 20px 80px; }
h1 { font-size: 2em; line-height: 1.25; } h2 { margin-top: 2em; line-height: 1.3; } h3 { margin-top: 1.6em; }
a { color: #19f3a4; } hr { border: 0; border-top: 1px solid #1f232b; margin: 2em 0; }
code { background: #171a21; border-radius: 5px; padding: 2px 6px; font-size: .9em; overflow-wrap: anywhere; }
pre { background: #111318; border: 1px solid #23272f; border-radius: 10px; padding: 14px 110px 14px 16px; white-space: pre-wrap; position: relative; min-height: 56px; }
pre code { background: none; padding: 0; }
pre button { position: absolute; top: 8px; right: 8px; }
button, .bouton { font: inherit; font-size: 15px; color: #e9ecef; background: #1b1f28; border: 1px solid #2b303a; border-radius: 8px;
  padding: 8px 14px; cursor: pointer; text-decoration: none; display: inline-block; }
.principal { background: linear-gradient(90deg, #19f3a4, #1c6bff); color: #050505; font-weight: 600; border: 0; }
.tableau { overflow-x: auto; } table { border-collapse: collapse; width: 100%; font-size: .94em; }
th, td { border: 1px solid #23272f; padding: 9px 12px; text-align: left; vertical-align: top; } th { background: #111318; }
blockquote { margin: 1.2em 0; padding: 4px 18px; border-left: 4px solid #1c6bff; background: #111318; border-radius: 0 8px 8px 0; }
img { max-width: 100%; height: auto; border-radius: 8px; }
.cartes { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 14px; margin: 24px 0; }
.carte { background: #111318; border: 1px solid #1f232b; border-radius: 12px; padding: 18px; display: flex; flex-direction: column; gap: 8px; }
.carte h2 { margin: 0; font-size: 1.15em; } .carte p { margin: 0; color: #b6bcc4; font-size: .94em; flex: 1; }
footer { color: #8d9299; font-size: 14px; text-align: center; padding: 24px; border-top: 1px solid #1f232b; }
"""
JS = """
document.querySelectorAll('pre').forEach(p => {
  const b = document.createElement('button'); b.textContent = 'Copier';
  b.onclick = () => navigator.clipboard.writeText(p.querySelector('code').innerText.trim()).then(() => {
    b.textContent = 'Copié ✔'; setTimeout(() => b.textContent = 'Copier', 2000); });
  p.appendChild(b); });
"""


def page(title, body, base, current=None):
    nav = "".join(f'<a href="{base}guides/{PAGES[m][0]}.html"{" aria-current=page" if m == current else ""}>{PAGES[m][1]}</a>'
                  for m in MENU)
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — IXIN OS</title>
<meta name="description" content="Installer IXIN OS gratuitement sur un PC, un Chromebook, une tablette ou un téléphone : guides pas à pas pour débutants.">
<link rel="icon" href="{base}site/mobile/logo.png">
<style>{CSS}</style>
</head>
<body>
<header><a class="logo" href="{base}index.html"><img src="{base}site/mobile/logo.png" alt="">IXIN OS</a>{nav}</header>
<main>
{body}
</main>
<footer>IXIN OS est gratuit et en version bêta. Sauvegardez vos fichiers avant toute installation.
<br><a href="{REPO}/issues">Demander de l'aide</a> · <a href="{REPO}">Code source</a></footer>
<script>{JS}</script>
</body>
</html>
"""


def slug(value, _separator):
    """Ancres identiques à celles de GitHub : les mêmes liens marchent aux deux endroits."""
    return re.sub(r"[^\w\- ]", "", value.strip().lower()).replace(" ", "-")


def convert(name):
    with open(os.path.join(ROOT, "docs", name), encoding="utf-8") as f:
        text = f.read()
    title = re.search(r"^# (.+)$", text, re.M).group(1)
    # Python-Markdown veut 4 espaces dans les listes, GitHub en accepte 2 ou 3
    out, fence = [], False
    for line in text.split("\n"):
        m = re.match(r"^( +)(.*)$", line)
        if m and len(m.group(1)) % 4:
            line = " " * (4 * (len(m.group(1)) // 4 + 1)) + m.group(2)
        # … et une ligne vide avant une liste
        if re.match(r"^\s*([-*]|\d+\.) ", line) and out and out[-1].strip() and not re.match(r"^\s*([-*>|]|\d+\.) ?", out[-1]) \
                and not out[-1].startswith(" "):
            out.append("")
        out.append(line)
    body = markdown.markdown("\n".join(out), extensions=["tables", "fenced_code", "toc", "md_in_html", "pymdownx.superfences"],
                             extension_configs={"toc": {"slugify": slug}})
    body = body.replace("<table>", '<div class="tableau"><table>').replace("</table>", "</table></div>")
    body = re.sub(r'(src|href)="screenshots/', r'\1="../site/screenshots/', body)

    def link(m):
        target, anchor = m.group(1), m.group(2) or ""
        if target in PAGES:
            return f'href="{PAGES[target][0]}.html{anchor}"'
        return f'href="{REPO}/blob/HEAD/docs/{target}{anchor}"'
    return title, re.sub(r'href="([\w-]+\.md)(#[^"]*)?"', link, body)


def main(site):
    os.makedirs(os.path.join(site, "guides"), exist_ok=True)
    made = {}
    for name, (short, _) in PAGES.items():
        title, body = convert(name)
        made[short] = body
        with open(os.path.join(site, "guides", short + ".html"), "w", encoding="utf-8") as f:
            f.write(page(title, body, "../", name))
    setup = f"{REPO}/releases/latest/download/IXIN-OS-Setup.exe"
    cards = [
        ("🪟 PC Windows 10 ou 11", "Installer à côté de Windows sans clé USB, essayer dans une fenêtre, ou créer une clé USB : un seul programme.",
         f'<a class="bouton principal" href="{setup}">Télécharger IXIN OS Setup</a>', "windows"),
        ("💾 Autre PC, même vieux", "PC sans Windows, Linux, Mac Intel, démarrage UEFI ou BIOS : avec une clé USB de 8 Go.", "", "cle-usb"),
        ("🖥️ Juste essayer", "IXIN OS dans une fenêtre de votre ordinateur, Windows, Linux ou Mac Intel. Rien n'est modifié.", "", "machine-virtuelle"),
        ("💻 Chromebook", "Le bureau IXIN par-dessus ChromeOS, ou à la place (avancé).", "", "chromebook"),
        ("📱 Tablette et téléphone", "Le bureau IXIN sur Android, sans rien déverrouiller ni perdre.", "", "tablette-telephone"),
        ("❓ Je ne sais pas", "Le tableau qui dit quoi choisir, et ce qui n'est pas possible.", "", "choisir"),
    ]
    body = ("<h1>Installer IXIN OS</h1><p>Gratuit, en français, avec un guide pas à pas pour chaque appareil. "
            "Choisissez le vôtre :</p><div class='cartes'>" +
            "".join(f"<div class='carte'><h2>{t}</h2><p>{d}</p>{b}<a class='bouton' href='guides/{g}.html'>Ouvrir le guide</a></div>"
                    for t, d, b, g in cards) +
            f"</div><p><a href='{REPO}/releases/latest'>Dernière version et tous ses fichiers</a> · "
            "<a href='guides/mises-a-jour.html'>Comment IXIN OS se met à jour</a></p>")
    with open(os.path.join(site, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("Télécharger et installer", body, ""))

    # Aucun lien interne ni image cassés
    bad = []
    for short, body in made.items():
        for target in re.findall(r'(?:href|src)="([^"]+)"', body):
            if target.startswith(("http", "mailto")):
                continue
            path, _, anchor = target.partition("#")
            if path.startswith("../site/"):
                if not os.path.exists(os.path.join(site, path[3:])):
                    bad.append(f"{short} → {target}")
            else:
                other = path[:-5] if path else short
                if other not in made or (anchor and f'id="{anchor}"' not in made[other]):
                    bad.append(f"{short} → {target}")
    if bad:
        sys.exit("liens cassés :\n  " + "\n  ".join(bad))
    print(f"guides : {len(made)} pages et l'accueil")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage : prepare-guides.py <site>")
    main(sys.argv[1])
