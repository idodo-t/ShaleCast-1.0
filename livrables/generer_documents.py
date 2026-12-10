"""Génère les versions Word et PowerPoint à partir des sources Markdown locales."""
from pathlib import Path
import re
import zipfile
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent


def add_rich_text(paragraph, text):
    for part in re.split(r"(\*\*.*?\*\*|`.*?`|\*.*?\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name, run.font.size = "Consolas", Pt(9)
            run.font.color.rgb = RGBColor(18, 104, 112)
        elif part.startswith("*") and part.endswith("*"):
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)


def cell_shading(cell, color):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    props = cell._tc.get_or_add_tcPr()
    shade = OxmlElement("w:shd")
    shade.set(qn("w:fill"), color)
    props.append(shade)


def build_docx():
    source = (ROOT / "contenu_rapport.md").read_text(encoding="utf-8").splitlines()
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin, sec.bottom_margin = Inches(.72), Inches(.68)
    sec.left_margin, sec.right_margin = Inches(.82), Inches(.78)
    styles = doc.styles
    styles["Normal"].font.name, styles["Normal"].font.size = "Aptos", Pt(10.5)
    styles["Normal"].font.color.rgb = RGBColor(38, 53, 65)
    styles["Normal"].paragraph_format.space_after = Pt(6)
    for name, size, color in [("Title", 28, "163B52"), ("Heading 1", 19, "163B52"),
                              ("Heading 2", 14, "087E79"), ("Heading 3", 11, "31576A")]:
        style = styles[name]
        style.font.name, style.font.size = "Aptos Display", Pt(size)
        style.font.bold, style.font.color.rgb = True, RGBColor.from_string(color)
        style.paragraph_format.space_before, style.paragraph_format.space_after = Pt(11), Pt(5)
    header = sec.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.add_run("PUITS IA  /  RAPPORT DE PROJET").font.color.rgb = RGBColor(105, 125, 135)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Projet de déploiement d’applications intelligentes  •  ")
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)

    i = 0
    while i < len(source):
        line = source[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(source) and source[i].strip().startswith("|"):
                cells = [c.strip() for c in source[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                table = doc.add_table(rows=1, cols=len(rows[0]))
                table.alignment, table.style = WD_TABLE_ALIGNMENT.CENTER, "Light Shading Accent 1"
                for row_i, cells in enumerate(rows):
                    row = table.rows[0] if row_i == 0 else table.add_row()
                    for j, value in enumerate(cells):
                        cell = row.cells[j]
                        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                        p = cell.paragraphs[0]
                        add_rich_text(p, value)
                        for run in p.runs:
                            run.font.size = Pt(8.4)
                            if row_i == 0:
                                run.bold = True
                                run.font.color.rgb = RGBColor(255, 255, 255)
                        if row_i == 0:
                            cell_shading(cell, "163B52")
                        elif row_i % 2 == 0:
                            cell_shading(cell, "F1F6F6")
                doc.add_paragraph().paragraph_format.space_after = Pt(1)
            continue
        if line.startswith("# "):
            p = doc.add_paragraph(style="Title" if i < 2 else "Heading 1")
            add_rich_text(p, line[2:])
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(82)
                p.paragraph_format.space_after = Pt(20)
        elif line.startswith("## "):
            heading = line[3:]
            if heading == "Résumé":
                doc.add_page_break()
            p = doc.add_heading(heading, level=1)
            if i < 8:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(12)
                p.paragraph_format.space_after = Pt(10)
        elif line.startswith("### "):
            doc.add_heading(line[4:], level=2)
        elif line.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(.25)
            p.paragraph_format.right_indent = Inches(.25)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(8)
            add_rich_text(p, line[2:])
            for run in p.runs:
                run.italic = True
                run.font.color.rgb = RGBColor(75, 105, 115)
        elif re.match(r"^\d+\. ", line):
            p = doc.add_paragraph(style="List Number")
            add_rich_text(p, re.sub(r"^\d+\. ", "", line))
        elif line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_rich_text(p, line[2:])
        else:
            p = doc.add_paragraph()
            add_rich_text(p, line)
            if i < 12:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(7)
                for run in p.runs:
                    run.font.size = Pt(12)
        i += 1

    out = ROOT / "Rapport_Puits_IA_EMSI.docx"
    doc.save(out)
    return out


SLIDES = [
    ("Simulateur intelligent de puits", "Estimation de l’EUR des puits de gaz de schiste", ["EMSI — Rabat · Cycle d’Ingénieur d’État IA & Data Science", "Module : Déploiement d’Applications Intelligentes", "Auteur : [Nom] · Professeur : Prof. H. NACIRI · 2026–2027"]),
    ("Contexte et motivation", "Pourquoi estimer l’EUR ?", ["L’EUR résume la récupération totale estimée sur la vie d’un puits.", "Elle dépend de paramètres de conception, de fracturation et de réservoir.", "Le machine learning fournit une estimation rapide à partir de cas antérieurs.", "Le projet relie modèle, API, interface et déploiement."]),
    ("Problématique et objectifs", "Rendre le modèle utilisable et compréhensible", ["Préparer les données et entraîner une régression.", "Évaluer le modèle hors pli et afficher une plage d’incertitude.", "Servir la prédiction par une API validée et protégée.", "Permettre de simuler et comparer des scénarios."]),
    ("Données et cible", "506 observations — 14 entrées — 1 cible", ["13 variables numériques d’ingénierie / réservoir et une catégorie encodée.", "Category : New_Design = 1 ; Vintage = 0.", "Cible EUR : récupération ultime estimée, exprimée en Bcf dans la documentation associée.", "EUR observée : 7 à 22 Bcf ; moyenne : 12,85 Bcf."]),
    ("Variables explicatives", "Ce que le modèle reçoit en entrée", ["Conception : espacements, longueur latérale, type de design.", "Fracturation : fluide par pied, débit d’injection, charge de proppant.", "Réservoir : épaisseur, porosité, ISIP, saturation en eau, gradient, dip.", "Unités et sens de LG à confirmer dans la source primaire du CSV."]),
    ("Pipeline de machine learning", "Des observations à un bundle déployable", ["Nettoyage des noms et encodage de la catégorie.", "Transformation de la cible : log(EUR).", "Gradient Boosting : médiane + quantiles 10 % et 90 %.", "400 estimateurs • learning_rate 0,03 • max_depth 3 • subsample 0,7.", "Bundle sauvegardé dans models/model.pkl."]),
    ("Validation et résultats", "GroupKFold à cinq plis", ["Les groupes géologiques restent ensemble pendant la validation.", "R² = 0,879 — ce n’est pas un pourcentage de précision.", "MAE = 0,73 dans l’unité de la cible.", "Couverture empirique de l’intervalle : 0,804 pour une cible 0,80.", "Résultats du bundle local ; pas de garantie hors domaine."]),
    ("Architecture de l’application", "Un flux clair du navigateur au modèle", ["Navigateur → Flask (port 5001) → FastAPI (port 8000).", "Pydantic vérifie les champs et les bornes du jeu.", "Predictor calcule EUR, intervalle et variations isolées.", "SQLite conserve l’historique des scénarios.", "La clé API vient de l’environnement."]),
    ("Fonctions de l’interface", "Explorer, comparer, comprendre", ["Simulateur à curseurs et coupe géologique illustrative.", "Laboratoire : variation p10/p90 d’un facteur à la fois.", "Comparaison et historique des scénarios.", "Vue de qualité du modèle.", "Flux en direct = entrées artificielles, pas de télémétrie réelle."]),
    ("Démonstration", "Un scénario de référence puis une variante", ["Référence médiane : EUR ≈ 12,31 Bcf ; intervalle 11,51–13,69.", "Variante : longueur latérale 11 000 ; proppant 3 100.", "EUR prédite ≈ 18,50 Bcf ; intervalle 13,36–20,56.", "Enregistrer les deux scénarios puis ouvrir Comparer.", "Illustration du modèle, pas preuve de causalité ni cas réel."]),
    ("MLOps, limites et perspectives", "Préparer la reproductibilité", ["DVC décrit le pipeline ; MLflow suit paramètres et métriques.", "SHAP est calculé à l’entraînement ; les barres UI sont des variations isolées.", "CI prévoit entraînement, tests et build Docker.", "Limites : petit échantillon, pas de validation externe, pas de coûts.", "Suite : vérifier métadonnées, tester baselines, valider sur données externes."]),
    ("Conclusion", "Une chaîne de bout en bout", ["Données → modèle → API → interface → déploiement.", "Valeur : rendre l’exploration de scénarios accessible et montrer l’incertitude.", "Usage actuel : pédagogique et exploratoire.", "Merci — Questions ?"]),
]


def shape(shape_id, name, x, y, cx, cy, text="", fill=None, color="193B50", size=1800, bold=False, align="l", geom="rect"):
    tx = ""
    if text:
        paras = []
        for line in text.split("\n"):
            paras.append(f'<a:p><a:pPr marL="0" indent="0" algn="{align}"/><a:r><a:rPr lang="fr-FR" sz="{size}" b="{1 if bold else 0}" dirty="0"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Aptos"/></a:rPr><a:t>{escape(line)}</a:t></a:r><a:endParaRPr lang="fr-FR" sz="{size}"/></a:p>')
        tx = '<p:txBody><a:bodyPr wrap="square" anchor="ctr"/><a:lstStyle/>' + ''.join(paras) + '</p:txBody>'
    fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom>{fill_xml}<a:ln><a:noFill/></a:ln></p:spPr>{tx}</p:sp>'


def slide_xml(index, title, subtitle, bullets):
    W, H = 12192000, 6858000
    if index == 1:
        tree = '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        tree += shape(2, "Fond", 0, 0, W, H, fill="FFFFFF")
        tree += shape(3, "Cadre supérieur", 0, 0, W, 85000, fill="4C7FE8")
        tree += shape(4, "Cadre gauche", 0, 0, 85000, H, fill="4C7FE8")
        tree += shape(5, "Cadre inférieur", 0, H-85000, W, 85000, fill="4C7FE8")
        tree += shape(6, "Cadre droit", W-85000, 0, 85000, H, fill="4C7FE8")
        tree += shape(7, "Établissement", 1000000, 420000, 10292000, 340000, "ÉCOLE MAROCAINE DES SCIENCES DE L’INGÉNIEUR (EMSI) — RABAT", color="101A72", size=1900, bold=True, align="ctr")
        tree += shape(8, "Cycle", 1000000, 790000, 10292000, 300000, "Cycle d’Ingénieur d’État en Intelligence Artificielle et Data Science", color="101A72", size=1500, bold=True, align="ctr")
        tree += shape(9, "Module", 1000000, 1110000, 10292000, 300000, "Module : Déploiement d’Applications Intelligentes", color="101A72", size=1450, bold=True, align="ctr")
        tree += shape(10, "Bandeau titre", 950000, 1830000, 10492000, 1670000, fill="08086F", geom="roundRect")
        tree += shape(11, "Titre", 1200000, 2070000, 10000000, 720000, "Simulateur intelligent d’estimation de l’EUR", color="FFFFFF", size=2900, bold=True, align="ctr")
        tree += shape(12, "Sous-titre", 1200000, 2850000, 10000000, 350000, "des puits de gaz de schiste", color="D7E3FF", size=2100, align="ctr")
        tree += shape(13, "Auteur", 650000, 4760000, 3600000, 700000, "Réalisé par :\n[Nom et prénom]", color="101A72", size=1550, bold=True, align="ctr")
        tree += shape(14, "Professeur", 4350000, 4760000, 3600000, 700000, "Professeur :\nProf. H. NACIRI", color="101A72", size=1550, bold=True, align="ctr")
        tree += shape(15, "Année", 8050000, 4760000, 3600000, 700000, "Année universitaire :\n2026–2027", color="101A72", size=1550, bold=True, align="ctr")
        tree += '</p:spTree>'
        return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>{tree}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'
    body = '\n'.join('•  ' + b for b in bullets)
    tree = '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
    tree += shape(2, "Fond", 0, 0, W, H, fill="F5F8FA")
    tree += shape(3, "Bandeau", 0, 0, W, 105000, fill="087E79")
    tree += shape(4, "Titre", 600000, 390000, 10800000, 750000, title, color="173B52", size=2700, bold=True)
    tree += shape(5, "Sous-titre", 620000, 1130000, 10600000, 450000, subtitle, color="087E79", size=1550, bold=True)
    tree += shape(6, "Contenu", 700000, 1850000, 10800000, 4100000, body, color="294451", size=1900)
    tree += shape(7, "Pied", 600000, 6450000, 10800000, 250000, f"PUITS IA  •  PROJET DE DÉPLOIEMENT                                      {index:02d} / 12", color="71838C", size=950)
    tree += '</p:spTree>'
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="F5F8FA"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>{tree}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'


def build_pptx():
    out = ROOT / "Presentation_Puits_IA_EMSI.pptx"
    types = ['<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>', '<Default Extension="xml" ContentType="application/xml"/>', '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>', '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>', '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>', '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>']
    for n in range(1, len(SLIDES)+1):
        types.append(f'<Override PartName="/ppt/slides/slide{n}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
    ct = '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' + ''.join(types) + '</Types>'
    pres = '<?xml version="1.0" encoding="UTF-8"?><p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>' + ''.join(f'<p:sldId id="{256+n}" r:id="rId{n+1}"/>' for n in range(len(SLIDES))) + '</p:sldIdLst><p:sldSz cx="12192000" cy="6858000" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
    pres_rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>' + ''.join(f'<Relationship Id="rId{n+2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{n+1}.xml"/>' for n in range(len(SLIDES))) + '</Relationships>'
    master = '<?xml version="1.0" encoding="UTF-8"?><p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMap accent1="087E79" accent2="E66C4D" accent3="31576A" accent4="A5BEC5" accent5="163B52" accent6="F0B47E" bg1="FFFFFF" bg2="F5F8FA" folHlink="7030A0" hlink="0563C1" dk1="173B52" dk2="294451" lt1="FFFFFF" lt2="F5F8FA"/><p:sldLayoutIdLst><p:sldLayoutId id="1" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>'
    layout = '<?xml version="1.0" encoding="UTF-8"?><p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1"><p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
    rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/></Relationships>'
    master_rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/></Relationships>'
    layout_rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>'
    theme = '<?xml version="1.0" encoding="UTF-8"?><a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Puits IA"><a:themeElements><a:clrScheme name="Puits IA"><a:dk1><a:srgbClr val="173B52"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1><a:dk2><a:srgbClr val="294451"/></a:dk2><a:lt2><a:srgbClr val="F5F8FA"/></a:lt2><a:accent1><a:srgbClr val="087E79"/></a:accent1><a:accent2><a:srgbClr val="E66C4D"/></a:accent2><a:accent3><a:srgbClr val="31576A"/></a:accent3><a:accent4><a:srgbClr val="A5BEC5"/></a:accent4><a:accent5><a:srgbClr val="163B52"/></a:accent5><a:accent6><a:srgbClr val="F0B47E"/></a:accent6><a:hlink><a:srgbClr val="0563C1"/></a:hlink><a:folHlink><a:srgbClr val="7030A0"/></a:folHlink></a:clrScheme><a:fontScheme name="Aptos"><a:majorFont><a:latin typeface="Aptos Display"/></a:majorFont><a:minorFont><a:latin typeface="Aptos"/></a:minorFont></a:fontScheme><a:fmtScheme name="Puits"><a:fillStyleLst><a:solidFill><a:schemeClr val="accent1"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="accent1"/></a:solidFill><a:prstDash val="solid"/></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="lt1"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'
    root_rels = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/></Relationships>'
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("ppt/presentation.xml", pres)
        z.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
        z.writestr("ppt/slideMasters/slideMaster1.xml", master)
        z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", master_rels)
        z.writestr("ppt/slideLayouts/slideLayout1.xml", layout)
        z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", layout_rels)
        z.writestr("ppt/theme/theme1.xml", theme)
        for n, (title, subtitle, bullets) in enumerate(SLIDES, 1):
            z.writestr(f"ppt/slides/slide{n}.xml", slide_xml(n, title, subtitle, bullets))
            z.writestr(f"ppt/slides/_rels/slide{n}.xml.rels", rels)
    return out


if __name__ == "__main__":
    print("Créé :", build_docx())
    print("Créé :", build_pptx())
