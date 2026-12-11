# -*- coding: utf-8 -*-
"""Générateur du planning hebdomadaire WILBOW (A4 paysage, 1 page).
Format : 1 colonne = 1 jour. Les équipes/jointeurs sont rappelés dans chaque colonne,
au-dessus de leurs JMS. Pas de colonne de gauche.

Une SEULE source de données (PLANNING, avec le code C@W attaché à chaque
prestation via caw=) alimente DEUX documents distincts :
  - le planning chantier (mode "site")
  - le Check in @ Work pour le secrétariat (mode "caw")
Comme ça les deux PDF ne peuvent plus diverger entre eux."""
import datetime, sys, os, base64, html as H
from zoneinfo import ZoneInfo

# Logo : fichier "logo_wilbow.png" place a cote de ce script
_D = os.path.dirname(os.path.abspath(__file__))
LOGO = next((os.path.join(_D, f) for f in ("logo_wilbow.jpg", "logo_wilbow.png")
             if os.path.exists(os.path.join(_D, f))), None)
LOGO_B64 = base64.b64encode(open(LOGO, "rb").read()).decode() if LOGO else None
LOGO_MIME = "jpeg" if LOGO and LOGO.endswith(".jpg") else "png"

JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]

# ----------------------------------------------------------------- RESSOURCES
RESSOURCES = [
    dict(id="E1", label="Soufflage — Équipe 1", noms=["Bolmain Mickael", "Petit Gauthier"],
         c="#1d4ed8", bg="#eff6ff"),
    dict(id="E2", label="Soufflage — Équipe 2", noms=["Dominguez Miguel", "Feller Sam"],
         c="#0f766e", bg="#f0fdfa", fin_bloc=True),
    dict(id="JM", label="Jointeur", noms=["Meurisse Johan"], c="#c2410c", bg="#fff7ed"),
    dict(id="PM", label="Jointeur", noms=["Mattiuz Pierre"], c="#be123c", bg="#fff1f2"),
    dict(id="DP", label="Jointeur", noms=["Panait Dan"], c="#0369a1", bg="#f0f9ff"),
    dict(id="FH", label="Jointeur", noms=["Hanikenne Florian"], c="#4d7c0f", bg="#f7fee7"),
    dict(id="AN", label="Jointeur", noms=["Andreï"], c="#7e22ce", bg="#faf5ff"),
    dict(id="GA", label="Magasinier", noms=["Avenia Geoffrey"], c="#57534e", bg="#fafaf9",
         defaut="Dépôt", compact=True),
]

# ------------------------------------------------------------------- DONNEES
SEMAINE = 50
LUNDI = datetime.date(2026, 12, 7)
# Horodatage automatique : date + heure de generation (heure belge)
MAJ = datetime.datetime.now(ZoneInfo("Europe/Brussels"))

# caw= : nom du code Check in @ Work (clef du dict CODES). Sert a alimenter
# automatiquement le 2e PDF (secretariat) sans dict separe a maintenir a la main.
J = lambda jms, lib, note=None, t=None, url=None, q=None, caw=None: dict(
    jms=jms, lib=lib, note=note, t=t, url=url, q=q, caw=caw)
X = lambda lib, note=None, t=None, url=None, q=None, sub=None, caw=None: dict(
    jms=None, lib=lib, note=note, t=t, url=url, q=q, sub=sub, caw=caw)
A = lambda motif, q=None: dict(ligne_abs=motif, q=q)   # absence sur une partie de la journee
NUIT  = "Nuit 22h00–06h00"
JOUR  = "Journée"
MATIN = "Matin"
AM    = "Après-midi"

# Liens monday.com : n JMS -> URL de l item (https://wilbow.monday.com/boards/<board>/pulses/<item>)
LIENS = {
    "694012": "https://wilbow.monday.com/boards/5089236279/pulses/3408514476",
    "688836": "https://wilbow.monday.com/boards/5089236279/pulses/3211258684",
    "667920": "https://wilbow.monday.com/boards/5089236279/pulses/3051265437",
    "680254": "https://wilbow.monday.com/boards/5089236279/pulses/3303320449",
    "679615": "https://wilbow.monday.com/boards/5089236279/pulses/3361311624",
    "653023": "https://wilbow.monday.com/boards/5089236279/pulses/3298749043",
    "644532": "https://wilbow.monday.com/boards/5089236279/pulses/3298788684",
    "535674": "https://wilbow.monday.com/boards/5089236279/pulses/3416435511",
    "679363": "https://wilbow.monday.com/boards/5089236279/pulses/3157275187",
    "631501": "https://wilbow.monday.com/boards/5089236279/pulses/3309938588",
    "662517": "https://wilbow.monday.com/boards/5089236279/pulses/3425329207",
    "667936": "https://wilbow.monday.com/boards/5089236279/pulses/3257569955",
    "646297": "https://wilbow.monday.com/boards/5089236279/pulses/2831159605",
}
# Liens des chantiers sans numero JMS
CAT   = "https://wilbow.monday.com/boards/5089236279/pulses/3012698475"  # Fibre connexion Caterpillar Gensets
SIGN  = "https://wilbow.monday.com/boards/5089236279/pulses/2832088996"  # SignaDyn - Zone D - Soufflage et Soudage reste zone D
FH32  = "https://wilbow.monday.com/boards/5089236279/pulses/2986868036"  # FH 32 FEED-IN
LG2202 = "https://wilbow.monday.com/boards/5089236279/pulses/3399608088"  # LG 2202 A
BW4583 = "https://wilbow.monday.com/boards/5089236279/pulses/3416311822"  # BW 4583 A
FH40  = "https://wilbow.monday.com/boards/5089236279/pulses/3288631715"  # FH 40 Feed-In
ROP   = "https://wilbow.monday.com/boards/5089236279/pulses/2697093519"  # ROP BTV
HERON = "https://wilbow.monday.com/boards/5089236279/pulses/3151190410"  # SWDE TEGEC Test pression Héron
MOVE41 = "https://wilbow.monday.com/boards/5089236279/pulses/3218880657"  # Vérification Move Rop 41FEX
VICINAL = "https://wilbow.monday.com/boards/5089236279/pulses/3159304163"  # 603753 + 671456, rue Du Vicinal, Clavier
FH44 = "https://wilbow.monday.com/boards/5089236279/pulses/3241665311"  # FH 44 Feed-in
HT1517C = "https://wilbow.monday.com/boards/5089236279/pulses/3264374398"  # HT 1517C
BORNESLG = "https://wilbow.monday.com/boards/5089236279/pulses/3297165250"  # Bornes Liege Expo
VALBENOIT = "https://wilbow.monday.com/boards/5089236279/pulses/3292906173"  # Val Benoit et Grosses-Battes CCTV
DIGN = "https://wilbow.monday.com/boards/5089236279/pulses/2725054102"  # 4020 Leman/Digneffe CA120
FEXHE = "https://wilbow.monday.com/boards/5089236279/pulses/2958713654"  # 622272 - IS_MP Cable definitif branche 12835


ABS = lambda motif: dict(absence=motif)
BARRE = dict(barre=True)  # case barrée en diagonale : personne partie / plus dispo

# ---- Codes Check in @ Work (source : "Code Check-in @ Work.pdf") -------------
CODES = {
    "BTO":                "1Y102TG6Z4BDZ",
    "APK 5.1":            "1Y102Q9PUF4RZ",
    "APK 5.2":            "1Y102Q9PUQF1Z",
    "FIFTHNET":           "1Y101P4M8XGQZ",
    "EQUANS-CAMERA-CCTV": "1Y100001PT2KZ",
    "EQUANS TEC":         "1Y102RU2G2V2Z",
    "EQUANS VILLE LIEGE": "1Y102W09AS72Z",
    "TEC VILLE LIEGE":    "1Y102VKAJXDPZ",
    "CIRCUIT FANCORCHAMPS":"1Y102HQPJ7BMZ",
    "PANDA+":             "1Y101X196YRXZ",
    "EOLIENNES SPRIMONT": "1Y102T9G0HRWZ",
    "SWDE BIERSET":       "1Y102QB6APTGZ",
    "SWDE VIELSALM":      "1Y102LLQH64XZ",
    "SWDE VILLERS":       "1Y102NZJETTAZ",
    "SWDE HUCCORGNE":     "1Y102QZML7WGZ",
    "GO FIBER":           "1Y102XHX3W2MZ",
    "CATERPILLAR":        "1Y102SV8BK22Z",
    # Releve sur la declaration de travaux affichee sur site (photo du
    # 09/11) : Bureau d Electronique Appliquee, rue Louis Plescia, Ougree.
    # Code confirme par Geoffrey le 09/11.
    "BEA OUGRÉE":         "1Y102UW3PMQCZ",
    # Releve sur la declaration de travaux affichee sur site (photo du
    # 02/12) : 1Y1-02X7EX8-E4-Z, rue du Progres 0, 5300 Andenne.
    # Maitre d ouvrage GLOBAL PROCESS AUTOMATION, declarant WILLY NAESSENS
    # INDUSTRIEBOUW. Nom retenu par Geoffrey : RUE DU PROGRES.
    "RUE DU PROGRÈS":     "1Y102X7EX8E4Z",
    # Prestation sans code Check in @ Work : le secretariat ne doit rien
    # encoder. Rendue explicitement plutot que laissee vide.
    "PAS DE CODE C@W":    "",
    # Le code existe mais n est pas encore connu : distinct du precedent.
    "C@W À DÉTERMINER":   "",
}

# Aucune substitution d equipe cette semaine : les entetes restent ceux de
# RESSOURCES.
NOMS_OVERRIDE = {
    # 03/12 : Gauthier Petit absent le lundi 07/12, Mickael travaille seul.
    # 04/12 : Mickael rejoint Miguel en Equipe 2 ; Sam Feller est retire
    # de l entete du lundi (« pour le moment »).
    ("E1", 0): ["Bolmain Mickael"],
    ("E2", 0): ["Dominguez Miguel", "Bolmain Mickael"],
    # 07/12 : mardi 08/12, les deux equipes sont recomposees — Bolmain et
    # Miguel en Equipe 1, Gauthier et Sam en Equipe 2.
    # 08/12 : Miguel est ABSENT. L Equipe 1 du mardi devient Bolmain +
    # Petit + Feller ; l Equipe 2 n a plus personne, son entete ne garde
    # que Miguel et sa case est barree.
    # 08/12 : Miguel absent le mardi ET le mercredi : meme composition les
    # deux jours.
    **{("E1", i): ["Bolmain Mickael", "Petit Gauthier", "Feller Sam"]
       for i in (1, 2)},
    ("E2", 1): ["Dominguez Miguel"],
    # 08/12 : mercredi 09/12 Miguel est PRESENT : l Equipe 2 c est lui,
    # avec Fabrice Gaspard et Geoffrey Avenia en renfort (pastille).
    ("E2", 2): ["Dominguez Miguel"],
    # 09/12 : jeudi 10/12, les equipes sont recomposees — Bolmain et Miguel
    # en Equipe 1, Gauthier et Sam en Equipe 2.
    ("E1", 3): ["Bolmain Mickael", "Dominguez Miguel"],
    ("E2", 3): ["Petit Gauthier", "Feller Sam"],
    # 11/12 : Miguel absent le vendredi, Sam passe en Equipe 1.
    ("E1", 4): ["Bolmain Mickael", "Petit Gauthier", "Feller Sam"],
    ("E2", 4): ["Dominguez Miguel"],
}



PLANNING = {
    # 03/12 : Johan sur le 694012 (OL - Electrabel, Quai du Halage 31,
    # Flemalle) le lundi 07/12. C@W PANDA+ confirme par Geoffrey.
    # 04/12 : le 694012 passe de JOHAN a PIERRE le lundi 07/12.
    ("PM", 0): [
        J("694012", "OL — Electrabel, Quai du Halage 31, Flémalle",
          caw="PANDA+"),
        J("680254", "RZ FTTH E2E — Rue de la Bellefleur 7/9, Blégny",
          "+ F. Hanikenne · S. Feller", "commun", q=AM, caw="PANDA+"),
    ],

    # 04/12 : Johan prend le 688836 (FQ ROP endommage 85AMAC/311, Amay),
    # le ROP reste sans date depuis le 30/11, avec Mike Wilvers et
    # Giuseppe Caruso. Ni l un ni l autre n a de ligne RESSOURCES.
    ("JM", 0): [J("688836", "FQ ROP endommagé 85AMAC/311 — Amay",
                  "+ M. Wilvers · G. Caruso", "commun", caw="PANDA+")],

    # 04/12 : l Equipe 2 sur le 667920 (FOX FEED OUT BUL 1 - BUL 2) le
    # lundi 07/12. Chantier BTO : rien n est encode sur Monday.
    # 07/12 : l Equipe 2 reste sur le 667920 le mardi 08/12 aussi.
    ("E2", 0): [J("667920", "FOX FEED OUT BUL 1 - BUL 2", caw="BTO")],
    # 08/12 : le FH 40 Loop 4 est ANNULE, Gauthier et Sam passant en
    # Equipe 1. L Equipe 2 n a plus personne ce mardi.
    ("E2", 1): ABS("ABSENT"),
    # 08/12 : mercredi 09/12, Miguel sur le 667920 avec Fabrice Gaspard et
    # Geoffrey Avenia. Chantier BTO : rien n est encode sur Monday.
    # 09/12 : Miguel est finalement ABSENT ce mercredi. Le 667920 est donc
    # ANNULE et la case de l Equipe 2 est barree ; Fabrice et Geoffrey
    # retournent sur les deux Burg-Reuland, leurs dossiers de la veille.
    ("E2", 2): ABS("ABSENT"),

    # 09/12 : jeudi 10/12, Bolmain et Miguel sur le 662517 (Pont de Lixhe,
    # situation definitive) PUIS le 667920. C@W PANDA+ pour le pont, BTO
    # pour le 667920 — ce dernier n est jamais encode sur Monday.
    # 11/12 (retroactif) : le 667920 n a PAS ete fait le jeudi 10/12 ; il
    # est retire de la case de l Equipe 1.
    ("E1", 3): [J("662517", "Pont de Lixhe — situation définitive",
                  caw="PANDA+")],
    # 09/12 : jeudi 10/12, Gauthier et Sam sur le FH 40 Loop 2 — le meme
    # item Monday que le FH 40 Feed-In. C@W FIFTHNET.
    # 11/12 (retroactif) : le FH 40 Loop 2 du jeudi est ANNULE — la ligne
    # reste visible pour garder la trace — et l Equipe 2 a enchaine sur le
    # 646297 (rue Denis Lecoq, Angleur) pour de la documentation.
    ("E2", 3): [
        X("FH 40 Loop 2", "ANNULÉ", url=FH40, caw="FIFTHNET"),
        J("646297", "RW Move Infrabel Angleur — Rue Denis Lecoq 41CHE0",
          "documentation", caw="PANDA+"),
    ],

    # 10/12 : vendredi 11/12, l Equipe 1 sur le 667936 (BB NEURON, nouveau
    # BBN cable entre 61TLB et 63LAV, part 1), C@W PANDA+ ; l Equipe 2 sur
    # le 667920 (BUL 1 - BUL 2), C@W BTO.
    # 11/12 : Miguel est ABSENT et Sam rejoint l Equipe 1. L Equipe 2 n a
    # donc plus personne : sa case est barree et le 667920 est ANNULE.
    ("E1", 4): [
        J("667936", "BB NEURON — nouveau BBN câble 61TLB ↔ 63LAV (part 1)",
          caw="PANDA+"),
        A("ABSENT", q="M. Dominguez"),
    ],
    ("E2", 4): ABS("ABSENT"),

    # 10/12 : Johan et Pierre gardent vendredi leurs chantiers du jeudi.
    ("JM", 4): [J("679615", "Feed out EUPEN FH01 — RAEREN FH07",
                  caw="GO FIBER")],
    ("PM", 4): [J("631501", "INTERCO BURGRE-01 BUR50", caw="PANDA+")],

    # Absence notee le 30/11 : Gauthier Petit et Avenia Geoffrey sont
    # ABSENTS le lundi 07/12. Mickael Bolmain travaille SEUL ce jour-la
    # (confirme le 03/12) : l entete du lundi ne porte que son nom et l
    # absence de Gauthier est rappelee en ligne nominative.
    ("E1", 0): [
        A("ABSENT", q="G. Petit"),
        A("→ ÉQUIPE 2", q="M. Bolmain"),
    ],
    # 07/12 : l Equipe 1 sur le 679615 (Feed out Eupen FH01 - Raeren FH07)
    # le mardi 08/12. C@W GO FIBER.
    # 08/12 : Miguel absent — Mickael, Gauthier et Sam forment l Equipe 1
    # et font le 679615 (Feed out Eupen FH01 - Raeren FH07), C@W GO FIBER.
    # Le 667920 qui y etait est ANNULE, comme le FH 40 Loop 4 de l Equipe 2.
    # 08/12 : Miguel est aussi absent le MERCREDI 09/12 ; l Equipe 1 garde
    # la meme composition et le meme chantier les deux jours.
    ("E1", 1): [
        J("679615", "Feed out EUPEN FH01 — RAEREN FH07", caw="GO FIBER"),
        A("ABSENT", q="M. Dominguez"),
    ],
    # 08/12 : Miguel est PRESENT le mercredi — plus d absence a signaler.
    # L Equipe 1 garde la meme composition et le meme chantier.
    ("E1", 2): [
        J("679615", "Feed out EUPEN FH01 — RAEREN FH07", caw="GO FIBER"),
        A("ABSENT", q="M. Dominguez"),
    ],
    ("GA", 0): ABS("ABSENT"),

    # 07/12 : Geoffrey Avenia, Fabrice Gaspard et Giuseppe Caruso sur les
    # deux Burg-Reuland le mardi 08/12, comme le jeudi 03/12 (S49) mais
    # avec Giuseppe en plus. Chantiers BTO : rien sur Monday.
    ("GA", 1): [
        J("653023", "Burg-Reuland FH01 cluster 19",
          "+ G. Caruso · F. Gaspard", "commun", caw="BTO"),
        J("644532", "Burg-Reuland FH01 cluster 2",
          "+ G. Caruso · F. Gaspard", "commun", caw="BTO"),
    ],
    # 09/12 : Geoffrey et Fabrice reviennent sur les deux Burg-Reuland,
    # leurs dossiers du mardi, SANS Giuseppe Caruso.
    # 09/12 : Geoffrey et Fabrice poursuivent les deux Burg-Reuland le
    # jeudi 10/12 aussi.
    # 10/12 : Geoffrey et Fabrice ne sont PAS sur chantier ce jeudi. Leurs
    # deux Burg-Reuland sont REPORTES au vendredi 11/12 ; le jeudi reprend
    # l affichage par defaut (Depot).
    **{("GA", i): [
        J("653023", "Burg-Reuland FH01 cluster 19",
          "+ F. Gaspard", "commun", caw="BTO"),
        J("644532", "Burg-Reuland FH01 cluster 2",
          "+ F. Gaspard", "commun", caw="BTO"),
    ] for i in (2, 4)},

    # 07/12 : Pierre sur le 679615 (Feed out Eupen FH01 - Raeren FH07) le
    # mercredi 09 et le jeudi 10/12, en jointage. C@W GO FIBER.
    # 08/12 : le mercredi de Pierre passe au 631501 (INTERCO BURGRE-01
    # BUR50) ; il ne garde le 679615 que le jeudi.
    ("PM", 2): [J("631501", "INTERCO BURGRE-01 BUR50", caw="PANDA+")],
    # 09/12 : le 631501 s ajoute au jeudi de Pierre, avant le 679615.
    # 09/12 : le 679615 du jeudi passe de PIERRE a JOHAN. Pierre ne garde
    # que le 631501.
    ("PM", 3): [J("631501", "INTERCO BURGRE-01 BUR50", caw="PANDA+")],
    ("JM", 3): [J("679615", "Feed out EUPEN FH01 — RAEREN FH07",
                  caw="GO FIBER")],
    # 07/12 : Pierre devait faire le FH 40 Loop 4 le mardi ; il est
    # REMPLACE par le 679363 (Neolegia Liege). Le FH 40 reste a l Equipe 2.
    ("PM", 1): [J("679363", "RZ 15SDU — Voie de l'Univers A1.2, Neolegia Liège",
                  caw="PANDA+")],

    # 07/12 : Johan sur le LG 2202 A le mardi 08/12 et sur le BW 4583 A le
    # mercredi 09/12. Deux chantiers SANS numero JMS : l intitule est
    # cliquable. C@W PANDA+ pour les deux, confirme par Geoffrey.
    # 07/12 : le 535674 (FTTH BF Liege - Feed-out FOx FH46) s ajoute a l
    # APRES-MIDI du mardi ET du mercredi. C@W PANDA+.
    ("JM", 1): [
        X("LG 2202 A", url=LG2202, caw="PANDA+"),
        J("535674", "FTTH BF Liège — Feed-out FOx FH46", q=AM, caw="PANDA+"),
    ],
    # 11/12 (retroactif) : le 535674 du MERCREDI n a pas ete fait ; il est
    # retire de la case de Johan, qui ne garde que le BW 4583 A. Le mardi
    # 08/12 reste inchange.
    ("JM", 2): [X("BW 4583 A", url=BW4583, caw="PANDA+")],

    # Dan, Florian et Andrei : BTO les cinq jours, reconduction habituelle.
    # 04/12 : Panait Dan est ABSENT toute la semaine 50 — il l etait deja
    # du 24/11 au 04/12, ce qui porte l absence a trois semaines.
    **{("DP", i): ABS("ABSENT") for i in range(5)},
    **{("FH", i): [X("BTO", caw="BTO")] for i in (1, 2, 3, 4)},
    # 04/12 : Florian sur le 680254 (Blegny) le lundi 07/12 AVEC SAM
    # FELLER, qui n a pas de ligne RESSOURCES : il apparait en pastille.
    # Pierre les rejoint l APRES-MIDI, apres son 694012. Le BTO du lundi
    # disparait.
    ("FH", 0): [J("680254", "RZ FTTH E2E — Rue de la Bellefleur 7/9, Blégny",
                  "+ S. Feller · P. Mattiuz (après-midi)", "commun",
                  caw="PANDA+")],
    **{("AN", i): [X("BTO", caw="BTO")] for i in range(5)},

    # Tout le reste de la semaine est a confirmer : cases grisees.
}

# --------------------------------------------------------------------- RENDU
NB_JOURS = 6 if any(k[1] == 5 for k in PLANNING) else 5
LARG = 100 / NB_JOURS

ABS_STYLE = {
    "CONGÉ":     ("#e2e8f0", "#475569"),
    "MALADIE":   ("#fee2e2", "#b91c1c"),
    "FORMATION": ("#ede9fe", "#5b21b6"),
    # Prestation sans code C@W : rendue comme un statut, elle ne genere aucune
    # ligne sur le tableau secretariat.
    "FRANCE ÉLÉVATEURS": ("#e2e8f0", "#475569"),
    "RÉCUP":     ("#cffafe", "#0e7490"),
    "ABSENT":    ("#e2e8f0", "#475569"),
    "EN ATTENTE":("#fef3c7", "#92400e"),
    "→ ÉQUIPE 1":("#dbeafe", "#1d4ed8"),
}

def cellule(r, i, DATA=None, mode="site"):
    noms_jour = NOMS_OVERRIDE.get((r["id"], i), r["noms"])
    if len(noms_jour) > 1:   # equipe : label sur sa ligne + noms en dessous
        noms = "<br>".join(H.escape(n) for n in noms_jour)
        hdr = (f'<div class="rlabel" style="color:{r["c"]};">{H.escape(r["label"])}</div>'
               f'<div class="rname">{noms}</div>')
    else:                    # individuel : nom + role sur la meme ligne
        hdr = (f'<div class="rname">{H.escape(noms_jour[0])}'
               f'<span class="rtag" style="color:{r["c"]};">{H.escape(r["label"])}</span></div>')
    v = (DATA if DATA is not None else PLANNING).get((r["id"], i))
    # Une nuit deborde sur la journee suivante. Pour qu elle ne masque rien,
    # la case du lendemain reserve la meme hauteur : on y rejoue la
    # prestation de la veille sous forme de spacer invisible. Inutile si
    # cette case est vide, le bloc ne recouvrant alors aucun contenu.
    # Une case d absence ne passe pas par la boucle de rendu : impossible d y
    # reserver la hauteur. Dans ce cas la nuit reste dans sa propre journee
    # plutot que de masquer le motif d absence du lendemain.
    suivant = (DATA if DATA is not None else PLANNING).get((r["id"], i + 1))
    # Le bloc de nuit s ancre au bas du CONTENU de sa propre case, pas au bas
    # de la ligne : si la case du lendemain est plus chargee, il recouvrirait
    # son texte. On ne l affiche donc a cheval que si le lendemain est vide ou
    # porte une simple absence, dont la hauteur est comparable.
    # 04/11 : le bloc de nuit est desormais TOUJOURS a cheval, meme quand le
    # lendemain porte des prestations. Le spacer invisible reserve sa hauteur
    # dans les deux cases, il se pose donc sous les chantiers de jour sans
    # recouvrir leur texte.
    peut_cheval = True
    veille = (DATA if DATA is not None else PLANNING).get((r["id"], i - 1)) if i else None
    reports = [dict(d, _spacer=True) for d in veille
               if isinstance(d, dict) and str(d.get("q") or "").lower().startswith("nuit")
               ] if isinstance(veille, list) else []

    # Une absence se rend normalement hors de la boucle des jobs, ce qui
    # empeche d y reserver la hauteur. Quand une nuit de la veille deborde
    # ici, on la bascule dans le flux des jobs via A(), qui sait l afficher.
    if isinstance(v, dict) and "absence" in v and reports:
        v = [A(v["absence"])] + reports

    # Meme probleme pour une case vide : le bandeau "aucun dossier confirme" se
    # rend hors de la boucle, donc sans reserver de hauteur, et le bloc de nuit
    # de la veille venait le recouvrir. Le bandeau est donc supprime sur ce
    # jour-la : la personne termine sa nuit ce matin, la case n est pas vide au
    # sens du planning. Seul le spacer invisible subsiste, ce qui aligne
    # exactement le bloc sur les deux journees.
    prefixe_vide = ""
    if v is None and reports:
        v = list(reports)

    # Symetrique du probleme ci-dessus, cote journee de DEPART. Le bloc de nuit
    # s ancre au bas du contenu de sa propre case. Si le lendemain porte une
    # absence, son contenu est plus haut d une pastille : le bloc remonte donc
    # au-dessus d elle et la recouvre. On reserve ici la hauteur de cette
    # pastille, en tete de la case de depart, pour aligner les deux journees.
    prefixe_nuit = ""
    # Uniquement si la case ne porte QUE la nuit : des qu elle contient aussi
    # des prestations de jour, elle est deja plus haute que la pastille du
    # lendemain et ce decalage n a plus lieu d etre — il ferait deborder la case.
    if (isinstance(v, list) and peut_cheval
            and isinstance(suivant, dict) and "absence" in suivant
            and v and all(str(d.get("q") or "").lower().startswith("nuit")
                          for d in v if isinstance(d, dict))):
        prefixe_nuit = (f'<div class="abs absspacer">'
                        f'<div class="absl">{H.escape(suivant["absence"])}</div></div>')

    if v is None:
        txt = r.get("defaut", "—")
        body = f'<div class="body empty"><div class="dash">{txt}</div></div>'
    elif isinstance(v, dict) and v.get("barre"):
        body = '<div class="body empty barre-body"></div><div class="barre-overlay"></div>'
    elif isinstance(v, dict) and "absence" in v:
        bg, fg = ABS_STYLE.get(v["absence"], ("#e2e8f0", "#475569"))
        body = (f'<div class="body abs" style="background:{bg};">'
                f'<div class="absl" style="color:{fg};">{H.escape(v["absence"])}</div></div>')
    else:
        jobs, nuits = [], []
        for d in v:
            per = ""
            n_inline = ""
            if d.get("q"):
                k = "nuit" if d["q"].lower().startswith("nuit") else "jour"
                # si une note accompagne la prestation, on la colle au badge
                # jour/nuit pour economiser une ligne
                if d.get("note"):
                    n_inline = (f'<span class="note inline n-{d["t"]}">'
                                f'{H.escape(d["note"])}</span>')
                per = (f'<div class="perline"><span class="per {k}">'
                       f'{H.escape(d["q"])}</span>{n_inline}</div>')
            if d.get("ligne_abs"):
                bg, fg = ABS_STYLE.get(d["ligne_abs"], ("#e2e8f0", "#475569"))
                if d.get("q") and not d["q"].lower().startswith(("nuit", "journ")):
                    # absence nominative : nom + statut sur une seule ligne
                    jobs.append(f'<div class="job compactabs">'
                                f'<span class="qui">{H.escape(d["q"])}</span>'
                                f'<span class="statut" style="background:{bg}; color:{fg};">'
                                f'{H.escape(d["ligne_abs"])}</span></div>')
                else:
                    jobs.append(f'<div class="job">{per}<div class="ligneabs" '
                                f'style="background:{bg}; color:{fg};">'
                                f'{H.escape(d["ligne_abs"])}</div></div>')
                continue
            n = "" if (n_inline or not d.get("note")) else \
                f'<span class="note n-{d["t"]}">{H.escape(d["note"])}</span>'

            if mode == "caw":
                # mode secretariat : on affiche le nom du code C@W en titre,
                # et le code en detail. Aucune info chantier/JMS.
                nom_caw = d.get("caw")
                titre = H.escape(nom_caw) if nom_caw else "?"
                cls = "jms nonum"
                detail = CODES.get(nom_caw, "") if nom_caw else ""
                lib = f'<div class="lib">{H.escape(detail)}</div>' if detail else ""
                if d.get("_spacer"):
                    # Hauteur reservee pour la nuit de la veille : jamais visible.
                    nuits.append(f'<div class="job chevalspacer">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
                elif peut_cheval and (d.get("q") or "").lower().startswith("nuit"):
                    # La nuit est ancree en bas de la ligne, a cheval sur les deux
                    # journees. Le spacer invisible qui la suit reserve sa hauteur en
                    # fin de case, dans la journee de depart comme dans la suivante.
                    nuits.append(f'<div class="job cheval">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
                    nuits.append(f'<div class="job chevalspacer">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
                else:
                    jobs.append(f'<div class="job">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
                continue

            url = d.get("url") or (LIENS.get(d["jms"]) if d["jms"] else None)
            titre = f'JMS {d["jms"]}' if d["jms"] else H.escape(d["lib"])
            cls = "jms" if d["jms"] else "jms nonum"
            if url:
                titre = (f'<a href="{H.escape(url, quote=True)}">{titre}'
                         f'<span class="ext">↗</span></a>')
            detail = d["lib"] if d["jms"] else d.get("sub")
            lib = f'<div class="lib">{H.escape(detail)}</div>' if detail else ""
            if d.get("_spacer"):
                # Hauteur reservee pour la nuit de la veille : jamais visible.
                nuits.append(f'<div class="job chevalspacer">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
            elif peut_cheval and (d.get("q") or "").lower().startswith("nuit"):
                # La nuit est ancree en bas de la ligne, a cheval sur les deux
                # journees. Le spacer invisible qui la suit reserve sa hauteur en
                # fin de case, dans la journee de depart comme dans la suivante.
                nuits.append(f'<div class="job cheval">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
                nuits.append(f'<div class="job chevalspacer">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
            else:
                jobs.append(f'<div class="job">{per}<div class="{cls}">{titre}</div>{lib}{n}</div>')
        body = ('<div class="body">' + prefixe_vide + prefixe_nuit
                + "".join(jobs + nuits) + "</div>")

    return (f'<td style="border-left-color:{r["c"]}; background:{r["bg"]}; position:relative;">'
            f'<div class="hdr">{hdr}</div>{body}</td>')

ths = "".join(
    f'<th class="day">{JOURS[i]}<span>{(LUNDI + datetime.timedelta(days=i)):%d/%m}</span></th>'
    for i in range(NB_JOURS))

def fusionner_caw(DATA):
    """Page Check in @ Work : le secretariat lit des codes, pas des chantiers.
    Deux prestations strictement identiques (meme code, meme quart, meme note)
    dans la meme case ne lui apprennent rien de plus -> on n en garde qu une.
    Rien n est fusionne des que le code, le quart ou la note different."""
    fusionne = {}
    for cle, v in DATA.items():
        if isinstance(v, list):
            vus, garde = set(), []
            for d in v:
                k = (d.get("caw"), d.get("q"), d.get("note"), d.get("ligne_abs"))
                if k in vus:
                    continue
                vus.add(k)
                garde.append(d)
            v = garde
        fusionne[cle] = v
    return fusionne

def make_rows(DATA, mode="site"):
    if mode == "caw":
        DATA = fusionner_caw(DATA)
    return "".join(
        f'<tr class="{"grp-end " if r.get("fin_bloc") else ""}{"compact" if r.get("compact") else ""}">'
        + "".join(cellule(r, i, DATA, mode) for i in range(NB_JOURS)) + "</tr>"
        for r in RESSOURCES)

fin = LUNDI + datetime.timedelta(days=NB_JOURS - 1)
MOIS = ["janvier","février","mars","avril","mai","juin","juillet","août",
        "septembre","octobre","novembre","décembre"]
if LUNDI.month == fin.month:
    periode = f"Du lundi {LUNDI.day} au {JOURS[NB_JOURS-1].lower()} {fin.day} {MOIS[fin.month-1]} {fin.year}"
else:
    periode = (f"Du lundi {LUNDI.day} {MOIS[LUNDI.month-1]} au {JOURS[NB_JOURS-1].lower()} "
               f"{fin.day} {MOIS[fin.month-1]} {fin.year}")

PIED_JMS = ('<b style="color:#1d4ed8;">JMS en bleu ↗</b>'
            ' = cliquable, ouvre le dossier dans monday.com')

def build(HLIGNE, rows, badge="PLANNING CONFIRMÉ", soustitre=None, pied2=None):
  return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>
@page {{  /* S43 : polices reduites de 2% le 15/09/2026
   pour absorber les nuits et les recups sans rien supprimer. */
 size:A4 landscape; margin:4mm 7mm 3mm 7mm; }}
* {{ box-sizing:border-box; }}
body {{ font-family:"DejaVu Sans",Arial,sans-serif; margin:0; color:#111827; }}
.head {{ display:flex; align-items:center; justify-content:space-between;
        border-bottom:2.235pt solid #0f172a; padding-bottom:1.2mm; margin-bottom:1.6mm; }}
.brand {{ font-size:15.2pt; font-weight:800; letter-spacing:2.235pt; color:#0f172a; line-height:1;
         flex:0 0 auto; }}
.brand img {{ display:block; height:9mm; width:auto; border-radius:1mm; }}
.brand small {{ display:block; font-size:5.45pt; font-weight:600; letter-spacing:1.163pt; color:#64748b; margin-top:.7mm; }}
.title {{ text-align:center; }}
.title .wk {{ font-size:11.6pt; font-weight:800; color:#0f172a; letter-spacing:.4.471pt; }}
.title .dt {{ font-size:7.42pt; color:#475569; margin-top:.7mm; font-weight:600; }}
.badge {{ text-align:right; }}
.badge .tag {{ display:inline-block; background:#15803d; color:#fff; font-size:6.98pt; font-weight:800;
              padding:1.3mm 2.8mm; border-radius:1.2mm; letter-spacing:.5.364pt; }}
.badge .maj {{ font-size:5.91pt; color:#64748b; margin-top:1.1mm; }}

table {{ width:100%; border-collapse:collapse; table-layout:fixed; }}
col {{ width:{LARG:.4f}%; }}
th.day {{ background:#0f172a; color:#fff; font-size:8.32pt; font-weight:800; letter-spacing:.6.258pt;
         padding:1mm 1mm; border:0.626pt solid #0f172a; text-transform:uppercase; text-align:center; }}
th.day span {{ display:block; font-size:6.8pt; font-weight:600; color:#cbd5e1; letter-spacing:0; }}

td {{ border:0.626pt solid #cbd5e1; border-left-width:2.146pt; border-left-style:solid;
     border-bottom:1.43pt solid #0f172a; vertical-align:top; padding:1.0mm 1.4mm; height:{HLIGNE}mm; }}
tr.grp-end td {{ border-bottom:2.683pt solid #0f172a; }}
tr.compact td {{ height:auto; }}
tr:last-child td {{ border-bottom:1.43pt solid #0f172a; }}
.hdr {{ padding-bottom:.3mm; margin-bottom:.5mm; border-bottom:0.626pt solid rgba(15,23,42,.18); }}
.rlabel {{ font-size:5.19pt; font-weight:800; letter-spacing:.7.154pt; text-transform:uppercase; }}
.rtag {{ font-size:5.01pt; font-weight:800; letter-spacing:.6.258pt; text-transform:uppercase; margin-left:1.4mm; }}
.rname {{ font-size:6.8pt; font-weight:700; color:#0f172a; line-height:1.1; margin-top:.3mm; }}

.body {{ }}
.body.empty {{ background:#eef2f6; border:0.537pt solid #d5dde5; border-radius:.8mm;
              text-align:center; padding:.8mm 0; }}
.body.abs {{ border-radius:.8mm; text-align:center; padding:1.5mm 0; }}
/* Bandeau "aucun dossier" d une case vide qui doit en plus reserver la
   hauteur d une nuit de la veille : meme aspect que .body.empty. */
.dashbar {{ background:#eef2f6; border:0.537pt solid #d5dde5; border-radius:.8mm;
           text-align:center; padding:.8mm 0; }}
/* Hauteur reservee pour la pastille d absence du lendemain, dans la case qui
   porte la nuit : jamais visible. */
.absspacer {{ visibility:hidden; border-radius:.8mm; text-align:center; padding:1.5mm 0; }}
.absl {{ font-size:7.6pt; font-weight:800; letter-spacing:1.072pt; }}
.job {{ line-height:1.2; }}
.job + .job {{ margin-top:.35mm; padding-top:.35mm; border-top:0.537pt dashed #94a3b8; }}
.jms {{ font-size:7.24pt; font-weight:800; color:#0f172a; }}
.jms.nonum {{ font-size:7.06pt; line-height:1.18; letter-spacing:.25pt; }}
.jms a, .jms.nonum a {{ color:#1d4ed8; text-decoration:none; }}
.ext {{ font-size:5.91pt; margin-left:.8mm; color:#1d4ed8; }}
.lib {{ font-size:6.17pt; color:#334155; margin-top:.2mm; line-height:1.15; }}
.lib.code {{ letter-spacing:.2.683pt; color:#1e293b; }}
.note {{ display:inline-block; font-size:5.45pt; font-weight:700; padding:.35mm 1.2mm;
        border-radius:.8mm; margin-top:.6mm; letter-spacing:.2.683pt; }}
.n-renfort {{ background:#fef3c7; color:#92400e; border:0.447pt solid #fcd34d; }}
.n-commun {{ background:#e0e7ff; color:#3730a3; border:0.447pt solid #a5b4fc; }}
.n-prov {{ background:#fff7ed; color:#c2410c; border:0.537pt dashed #fb923c; }}
.n-alt {{ background:#f1f5f9; color:#475569; border:0.537pt dashed #94a3b8; }}
.note.inline {{ margin-top:0; margin-left:1.2mm; }}
/* Prestation de nuit : bloc a cheval sur la frontiere des deux journees.
   Le bloc visible est en position absolue ; le spacer, invisible mais dans le
   flux, reserve exactement la meme hauteur pour que la ligne ne deborde pas. */
.job.cheval {{ position:absolute; left:50%; width:100%; bottom:0.8mm; z-index:5; margin-top:0;
        background:#0f172a; border-radius:1.2mm; padding:0.7mm 1.4mm; border-top:0;
        box-shadow:0 0 0 .6mm #ffffff; }}
.job.cheval .jms {{ color:#93c5fd; }}
.job.cheval .lib {{ color:#cbd5e1; }}
.job.cheval .per.nuit {{ background:#334155; color:#fff; }}
.job.chevalspacer {{ visibility:hidden; padding:0.7mm 1.4mm; border-top:0; margin-top:0; }}
.perline {{ margin-bottom:.2mm; }}
.per {{ display:inline-block; font-size:5.01pt; font-weight:800; letter-spacing:.5.364pt;
      text-transform:uppercase; padding:.3mm 1.2mm; border-radius:.7mm; }}
.per.jour {{ background:#e2e8f0; color:#334155; }}
.per.nuit {{ background:#1e293b; color:#fff; }}
.compactabs {{ display:flex; align-items:center; justify-content:space-between; gap:1.5mm; }}
.qui {{ font-size:6.62pt; font-weight:700; color:#0f172a; }}
.statut {{ font-size:5.55pt; font-weight:800; letter-spacing:.5.364pt; padding:.35mm 1.4mm;
         border-radius:.8mm; white-space:nowrap; }}
.job + .job.compactabs {{ margin-top:.6mm; padding-top:.6mm; }}
.ligneabs {{ font-size:6.62pt; font-weight:800; letter-spacing:.8.048pt; text-align:center;
           border-radius:.8mm; padding:.7mm 0; }}
.dash {{ font-size:6.8pt; color:#8a97a6; font-weight:600; }}
.barre-overlay {{ position:absolute; top:0; left:0; right:0; bottom:0; pointer-events:none;
  background:linear-gradient(to top right, transparent calc(50% - 0.5mm), #94a3b8 calc(50% - 0.5mm),
  #94a3b8 calc(50% + 0.5mm), transparent calc(50% + 0.5mm)); }}

.foot {{ display:flex; justify-content:space-between; align-items:center; margin-top:1.2mm;
        padding-top:1mm; border-top:0.894pt solid #cbd5e1; font-size:5.91pt; color:#64748b; }}
.foot b {{ color:#334155; }}
.key {{ display:inline-block; width:3mm; height:2.2mm; background:#eef2f6; border:0.537pt solid #d5dde5;
       vertical-align:-.3mm; margin-right:.8mm; }}
</style></head><body>
<div class="head">
  <div class="brand">{('<img src="data:image/' + LOGO_MIME + ';base64,' + LOGO_B64 + '" alt="SA Wilbow">')
                      if LOGO_B64 else 'WILBOW<small>PLANNING DE SEMAINE</small>'}</div>
  <div class="title"><div class="wk">SEMAINE {SEMAINE}{soustitre or ""}</div><div class="dt">{periode}</div></div>
  <div class="badge"><div class="tag">{badge}</div>
    <div class="maj">Mis à jour le {MAJ:%d/%m/%Y} à {MAJ:%Hh%M}</div></div>
</div>
<table><colgroup>{'<col>' * NB_JOURS}</colgroup>
<tr>{ths}</tr>
{rows}
</table>
<div class="foot">
  <div><span class="key"></span><b>Case grisée</b> = aucun dossier confirmé à ce jour</div>
  <div>{pied2 or PIED_JMS}</div>
  <div>La version la plus récente fait foi</div>
</div></body></html>"""

from weasyprint import HTML as W
import math

def hauteur_page(rows, badge, soustitre, pied2, quoi):
    """Cherche la hauteur de ligne la plus confortable qui tienne sur UNE page."""
    def pages(h):
        open("/tmp/_pl47.html", "w", encoding="utf-8").write(
            build(h, rows, badge, soustitre, pied2))
        return len(W(filename="/tmp/_pl47.html").render().pages)
    lo, hi = 4.0, 40.0
    if pages(lo) > 1:
        raise SystemExit(f"Contenu trop dense pour une page : {quoi}")
    for _ in range(12):
        mid = (lo + hi) / 2
        if pages(mid) == 1: lo = mid
        else: hi = mid
    lo = math.floor(lo * 10) / 10
    while lo > 4 and pages(lo) > 1: lo -= 0.1
    return round(lo, 1)

def corps(html):
    """Contenu du <body>, pour concatener les deux pages dans un seul document."""
    return html.split("<body>", 1)[1].rsplit("</body>", 1)[0]

# Un SEUL fichier PDF, deux pages : page 1 le planning chantier, page 2 le
# Check in @ Work. Les deux viennent du meme dict PLANNING, donc ils ne peuvent
# pas diverger. Chaque page garde sa propre hauteur de ligne optimale.
ROWS_SITE = make_rows(PLANNING, "site")
ROWS_CAW  = make_rows(PLANNING, "caw")
CAW_ST    = " — CHECK IN @ WORK"
CAW_PIED  = "Le code sous chaque intitulé = référence à encoder dans Check in @ Work"

h1 = hauteur_page(ROWS_SITE, "PLANNING CONFIRMÉ", None, None, "page 1 (planning chantier)")
h2 = hauteur_page(ROWS_CAW, "CHECK IN @ WORK", CAW_ST, CAW_PIED, "page 2 (Check in @ Work)")

def document(a, b):
    """Assemble les deux pages en un seul document."""
    d = build(a, ROWS_SITE, "PLANNING CONFIRMÉ", None, None)
    p2 = corps(build(b, ROWS_CAW, "CHECK IN @ WORK", CAW_ST, CAW_PIED))
    return d.replace("</body>", '<div style="break-before:page;">' + p2 + "</div></body>")

# Chaque page tient sur une feuille prise isolement, mais leur reunion peut en
# demander une troisieme. On resserre alors la plus haute des deux jusqu a
# obtenir exactement deux pages.
for _ in range(80):
    open("/tmp/_pl47.html", "w", encoding="utf-8").write(document(h1, h2))
    rendu = W(filename="/tmp/_pl47.html").render()
    if len(rendu.pages) == 2:
        break
    if h1 >= h2 and h1 > 4.0:
        h1 = round(h1 - 0.2, 1)
    elif h2 > 4.0:
        h2 = round(h2 - 0.2, 1)
    else:
        raise SystemExit("Impossible de tenir en deux pages meme au minimum.")
else:
    raise SystemExit("Convergence impossible vers deux pages.")

sortie = sys.argv[1] if len(sys.argv) > 1 else "Planning WILBOW - S50.pdf"
rendu.write_pdf(sortie)
print(f"OK -> {sortie}  (2 pages ; hauteurs de ligne {h1:.1f}mm et {h2:.1f}mm)")
