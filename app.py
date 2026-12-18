from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify
)
import sqlite3
import os
import json
import uuid
import re
from datetime import datetime, date, timedelta
from functools import wraps
from urllib.parse import quote
from werkzeug.utils import secure_filename


# ==========================================
# CONFIGURATION RIO STORE
# ==========================================

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY", "rio-store-cle-secrete-a-changer"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "rio_store.db")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "images")
UPLOAD_360_FOLDER = os.path.join(BASE_DIR, "static", "images", "360")
VIDEO_UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "videos")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(UPLOAD_360_FOLDER, exist_ok=True)
os.makedirs(VIDEO_UPLOAD_FOLDER, exist_ok=True)

MAX_IMAGES_360 = 72

NUMERO_WHATSAPP = "221767449860"
NUMERO_PAIEMENT = "221767449860"

INSTAGRAM_USER = "osario__osario"
SNAPCHAT_USER = "osario401"
INSTAGRAM_URL = f"https://www.instagram.com/{INSTAGRAM_USER}/"
SNAPCHAT_URL = f"https://www.snapchat.com/add/{SNAPCHAT_USER}"

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "rio2026")

CODE_PROMO = "RIO10"
TAUX_REMISE = 10

MOYENS_PAIEMENT = ["Wave", "Orange Money"]
STATUTS_PAIEMENT = ["En attente", "Payé", "Refusé"]

EXTENSIONS_AUTORISEES = {"png", "jpg", "jpeg", "webp", "gif"}
EXTENSIONS_VIDEO_AUTORISEES = {"mp4", "webm", "ogg"}


# ==========================================
# BASE DE DONNEES
# ==========================================

def connexion_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def initialiser_db():
    db = connexion_db()
    curseur = db.cursor()

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS produits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            categorie TEXT NOT NULL,
            prix REAL NOT NULL,
            image TEXT,
            images TEXT DEFAULT '[]',
            images_360 TEXT DEFAULT '[]',
            video TEXT,
            quantite INTEGER DEFAULT 0,
            promotion REAL DEFAULT 0,
            date_debut TEXT,
            date_fin TEXT,
            actif INTEGER DEFAULT 1,
            ventes INTEGER DEFAULT 0,
            date_creation TEXT DEFAULT CURRENT_TIMESTAMP,
            description TEXT DEFAULT '',
            tailles TEXT DEFAULT '[]',
            couleurs TEXT DEFAULT '[]'
        )
    """)

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS commandes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom_client TEXT NOT NULL,
            telephone TEXT NOT NULL,
            adresse TEXT NOT NULL,
            produits TEXT NOT NULL,
            total REAL NOT NULL,
            statut TEXT DEFAULT 'En attente',
            date_commande TEXT DEFAULT CURRENT_TIMESTAMP,
            moyen_paiement TEXT DEFAULT 'Wave',
            statut_paiement TEXT DEFAULT 'En attente',
            reference_paiement TEXT
        )
    """)

    curseur.execute("""
        CREATE TABLE IF NOT EXISTS avis (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom_client TEXT,
            nom_produit TEXT,
            produit_id INTEGER,
            note INTEGER,
            commentaire TEXT,
            statut TEXT DEFAULT 'En attente',
            date_avis TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migration des anciennes bases produits
    colonnes_produits = [
        c["name"] for c in curseur.execute(
            "PRAGMA table_info(produits)"
        ).fetchall()
    ]

    anciennes_colonnes_produits = [
        ("images", "TEXT DEFAULT '[]'"),
        ("images_360", "TEXT DEFAULT '[]'"),
        ("video", "TEXT"),
        ("ventes", "INTEGER DEFAULT 0"),
        ("date_creation", "TEXT"),
        ("description", "TEXT DEFAULT ''"),
        ("tailles", "TEXT DEFAULT '[]'"),
        ("couleurs", "TEXT DEFAULT '[]'")
    ]

    for nom, definition in anciennes_colonnes_produits:
        if nom not in colonnes_produits:
            curseur.execute(
                f"ALTER TABLE produits ADD COLUMN {nom} {definition}"
            )

    # Migration des anciennes bases commandes
    colonnes_commandes = [
        c["name"] for c in curseur.execute(
            "PRAGMA table_info(commandes)"
        ).fetchall()
    ]

    nouvelles_colonnes_commandes = [
        ("moyen_paiement", "TEXT DEFAULT 'Wave'"),
        ("statut_paiement", "TEXT DEFAULT 'En attente'"),
        ("reference_paiement", "TEXT")
    ]

    for nom, definition in nouvelles_colonnes_commandes:
        if nom not in colonnes_commandes:
            curseur.execute(
                f"ALTER TABLE commandes ADD COLUMN {nom} {definition}"
            )

    # Migration des anciennes bases avis
    colonnes_avis = [
        c["name"] for c in curseur.execute(
            "PRAGMA table_info(avis)"
        ).fetchall()
    ]

    nouvelles_colonnes_avis = [
        ("nom_client", "TEXT"),
        ("nom_produit", "TEXT"),
        ("produit_id", "INTEGER"),
        ("note", "INTEGER DEFAULT 5"),
        ("commentaire", "TEXT"),
        ("statut", "TEXT DEFAULT 'En attente'"),
        ("date_avis", "TEXT")
    ]

    for nom, definition in nouvelles_colonnes_avis:
        if nom not in colonnes_avis:
            curseur.execute(
                f"ALTER TABLE avis ADD COLUMN {nom} {definition}"
            )

    # Relier les anciens avis aux produits lorsque le nom
    # correspond exactement à un seul produit.
    anciens_avis = curseur.execute("""
        SELECT id, nom_produit
        FROM avis
        WHERE produit_id IS NULL
          AND TRIM(COALESCE(nom_produit, '')) != ''
    """).fetchall()

    for ancien_avis in anciens_avis:
        correspondances = curseur.execute("""
            SELECT id
            FROM produits
            WHERE LOWER(TRIM(nom)) = LOWER(TRIM(?))
        """, (ancien_avis["nom_produit"],)).fetchall()

        # On ne fait le lien que si un seul produit correspond.
        if len(correspondances) == 1:
            curseur.execute("""
                UPDATE avis
                SET produit_id = ?
                WHERE id = ?
            """, (
                correspondances[0]["id"],
                ancien_avis["id"]
            ))

    db.commit()
    db.close()


initialiser_db()


# ==========================================
# OUTILS
# ==========================================

def fichier_autorise(nom):
    return (
        "." in nom
        and nom.rsplit(".", 1)[1].lower() in EXTENSIONS_AUTORISEES
    )


def enregistrer_images(fichiers):
    chemins = []

    for fichier in fichiers[:3]:
        if fichier and fichier.filename and fichier_autorise(fichier.filename):
            extension = fichier.filename.rsplit(".", 1)[1].lower()
            nom = secure_filename(uuid.uuid4().hex + "." + extension)
            fichier.save(os.path.join(UPLOAD_FOLDER, nom))
            chemins.append(nom)

    return chemins


def _cle_tri_naturel(nom_fichier):
    return [
        int(morceau) if morceau.isdigit() else morceau.lower()
        for morceau in re.split(r"(\d+)", str(nom_fichier or ""))
    ]


def enregistrer_images_360(fichiers):
    fichiers_valides = [
        fichier for fichier in fichiers
        if fichier and fichier.filename and fichier_autorise(fichier.filename)
    ]
    fichiers_valides.sort(key=lambda f: _cle_tri_naturel(f.filename))

    chemins = []
    for index, fichier in enumerate(fichiers_valides[:MAX_IMAGES_360]):
        extension = fichier.filename.rsplit(".", 1)[1].lower()
        nom = secure_filename(f"{index:02d}_{uuid.uuid4().hex}.{extension}")
        fichier.save(os.path.join(UPLOAD_360_FOLDER, nom))
        chemins.append(nom)

    return chemins


def supprimer_fichiers_360(noms_fichiers):
    for nom in noms_fichiers or []:
        nom_sur = os.path.basename(str(nom or ""))
        if not nom_sur:
            continue
        chemin = os.path.join(UPLOAD_360_FOLDER, nom_sur)
        if os.path.isfile(chemin):
            try:
                os.remove(chemin)
            except OSError:
                pass


def enregistrer_video(fichier):
    if not fichier or not fichier.filename or "." not in fichier.filename:
        return None

    extension = fichier.filename.rsplit(".", 1)[1].lower()

    if extension not in EXTENSIONS_VIDEO_AUTORISEES:
        return None

    nom = secure_filename(uuid.uuid4().hex + "." + extension)
    fichier.save(os.path.join(VIDEO_UPLOAD_FOLDER, nom))

    return nom


def nettoyer_options(valeur):
    if isinstance(valeur, list):
        elements = valeur
    else:
        elements = str(valeur or "").replace("\n", ",").split(",")

    resultat = []

    for element in elements:
        element = str(element).strip()
        if element and element not in resultat:
            resultat.append(element)

    return resultat


def lire_options(valeur):
    try:
        resultat = json.loads(valeur or "[]")

        if isinstance(resultat, list):
            return [
                str(element).strip()
                for element in resultat
                if str(element).strip()
            ]

        return []

    except (ValueError, TypeError):
        return []


@app.template_filter("json_list")
def json_list_filter(valeur):
    return lire_options(valeur)


def calculer_prix(produit):
    prix = float(produit["prix"])
    promotion = float(produit["promotion"] or 0)

    debut = produit["date_debut"]
    fin = produit["date_fin"]
    aujourd_hui = date.today().isoformat()

    if promotion > 0 and debut and fin and debut <= aujourd_hui <= fin:
        return round(prix * (1 - promotion / 100), 2)

    return prix


app.jinja_env.globals["calculer_prix"] = calculer_prix


def normaliser_telephone(telephone):
    return re.sub(r"\D", "", str(telephone or ""))


def normaliser_statut_avis(statut):
    statut = str(statut or "").strip().lower()

    correspondances = {
        "publie": "Publie",
        "publié": "Publie",
        "publiee": "Publie",
        "publiée": "Publie",
        "public": "Publie",
        "approuve": "Publie",
        "approuvé": "Publie",
        "approuvee": "Publie",
        "approuvée": "Publie",
        "approved": "Publie",

        "en attente": "En attente",
        "attente": "En attente",
        "pending": "En attente",

        "refuse": "Refuse",
        "refusé": "Refuse",
        "refusée": "Refuse",
        "rejete": "Refuse",
        "rejeté": "Refuse",
        "rejected": "Refuse",

        "masque": "Masque",
        "masqué": "Masque",
        "masquee": "Masque",
        "masquée": "Masque",
        "hidden": "Masque"
    }

    return correspondances.get(statut, "En attente")


def admin_requis(fonction):
    @wraps(fonction)
    def verification(*args, **kwargs):
        if not session.get("admin_connecte"):
            flash("Connecte-toi pour accéder à cette page.", "error")
            return redirect(url_for("connexion_admin"))
        return fonction(*args, **kwargs)

    return verification


def obtenir_produit(produit_id):
    db = connexion_db()
    produit = db.execute(
        "SELECT * FROM produits WHERE id = ?",
        (produit_id,)
    ).fetchone()
    db.close()
    return produit


# ==========================================
# PAGE D'ACCUEIL
# ==========================================

@app.route("/")
def accueil():
    db = connexion_db()

    produits = db.execute("""
        SELECT * FROM produits
        WHERE actif = 1
        ORDER BY id DESC
    """).fetchall()

    nouveautes = produits[:8]

    meilleures_ventes = db.execute("""
        SELECT * FROM produits
        WHERE actif = 1
        ORDER BY ventes DESC
        LIMIT 8
    """).fetchall()

    avis = db.execute("""
        SELECT * FROM avis
        WHERE LOWER(TRIM(COALESCE(statut, ''))) IN (
            'publie',
            'publié',
            'publiee',
            'publiée',
            'public',
            'approuve',
            'approuvé',
            'approuvee',
            'approuvée',
            'approved'
        )
        ORDER BY id DESC
        LIMIT 30
    """).fetchall()

    # Récupérer les avis publiés et les classer par produit.
    avis_par_produit = {}

    avis_produits = db.execute("""
        SELECT *
        FROM avis
        WHERE produit_id IS NOT NULL
          AND LOWER(TRIM(COALESCE(statut, ''))) IN (
            'publie',
            'publié',
            'publiee',
            'publiée',
            'public',
            'approuve',
            'approuvé',
            'approuvee',
            'approuvée',
            'approved'
          )
        ORDER BY id DESC
    """).fetchall()

    for avis_item in avis_produits:
        produit_id = avis_item["produit_id"]

        avis_par_produit.setdefault(produit_id, []).append(avis_item)

    meilleures_ventes_ids = {p["id"] for p in meilleures_ventes}
    catalogue_produits = {}
    for p in produits:
        prix_final = float(calculer_prix(p))
        prix_orig = float(p["prix"])
        promo_val = float(p["promotion"] or 0)
        promo_active = promo_val > 0 and prix_final < prix_orig

        galerie = []
        if p["image"]:
            galerie.append(p["image"])
        for photo in lire_options(p["images"]):
            if photo and photo not in galerie and len(galerie) < 3:
                galerie.append(photo)

        avis_liste = [
            {
                "nom_client": a["nom_client"] or "Client",
                "note": max(1, min(5, int(a["note"] or 5))),
                "commentaire": a["commentaire"] or "",
                "date_avis": a["date_avis"] or ""
            }
            for a in avis_par_produit.get(p["id"], [])
        ]

        catalogue_produits[str(p["id"])] = {
            "id": p["id"],
            "nom": p["nom"] or "",
            "categorie": p["categorie"] or "",
            "description": p["description"] or "",
            "prix": prix_orig,
            "prix_final": prix_final,
            "promotion": int(promo_val) if promo_val == int(promo_val) else promo_val,
            "promo_active": promo_active,
            "quantite": int(p["quantite"] or 0),
            "top_vente": p["id"] in meilleures_ventes_ids and int(p["ventes"] or 0) > 0,
            "tailles": lire_options(p["tailles"]),
            "couleurs": lire_options(p["couleurs"]),
            "image": p["image"] or "",
            "images": galerie,
            "images_360": lire_options(p["images_360"]),
            "video": p["video"] or "",
            "avis": avis_liste
        }

    db.close()

    return render_template(
        "index.html",
        produits=produits,
        nouveautes=nouveautes,
        meilleures_ventes=meilleures_ventes,
        avis=avis,
        avis_par_produit=avis_par_produit,
        catalogue_produits=catalogue_produits,
        numero_whatsapp=NUMERO_WHATSAPP,
        numero_paiement=NUMERO_PAIEMENT,
        moyens_paiement=MOYENS_PAIEMENT,
        instagram_user=INSTAGRAM_USER,
        snapchat_user=SNAPCHAT_USER,
        instagram_url=INSTAGRAM_URL,
        snapchat_url=SNAPCHAT_URL
    )


# ==========================================
# CONNEXION ADMINISTRATEUR
# ==========================================

@app.route("/connexion", methods=["GET", "POST"])
def connexion_admin():
    if request.method == "POST":
        mot_de_passe = request.form.get("password", "")

        if mot_de_passe == ADMIN_PASSWORD:
            session["admin_connecte"] = True
            flash("Bienvenue dans RIO STORE !", "success")
            return redirect(url_for("administration"))

        flash("Mot de passe incorrect.", "error")

    return render_template("connexion.html")


@app.route("/deconnexion")
def deconnexion():
    session.pop("admin_connecte", None)
    flash("Déconnexion réussie.", "success")
    return redirect(url_for("accueil"))


# ==========================================
# TABLEAU DE BORD ADMIN
# ==========================================

@app.route("/admin")
@admin_requis
def administration():
    db = connexion_db()

    produits = db.execute(
        "SELECT * FROM produits ORDER BY id DESC"
    ).fetchall()

    commandes = db.execute(
        "SELECT * FROM commandes ORDER BY id DESC"
    ).fetchall()

    avis = db.execute("""
        SELECT avis.*, produits.nom AS nom_produit_associe
        FROM avis
        LEFT JOIN produits ON produits.id = avis.produit_id
        ORDER BY avis.id DESC
    """).fetchall()

    total_commandes = len(commandes)

    commandes_attente = sum(
        1 for c in commandes if c["statut"] == "En attente"
    )

    commandes_confirmees = sum(
        1 for c in commandes
        if c["statut"] in ("Confirmée", "En préparation", "Livrée")
    )

    commandes_annulees = sum(
        1 for c in commandes if c["statut"] == "Annulée"
    )

    statuts_ca = ("Confirmée", "En préparation", "Livrée")

    chiffre_affaires = sum(
        float(c["total"]) for c in commandes
        if c["statut"] in statuts_ca
    )

    graphique_labels = []
    graphique_ventes = []
    aujourd_hui = date.today()

    for i in range(6, -1, -1):
        jour = aujourd_hui - timedelta(days=i)
        date_jour = jour.isoformat()
        graphique_labels.append(jour.strftime("%d/%m"))

        montant_jour = db.execute("""
            SELECT COALESCE(SUM(total), 0) AS montant
            FROM commandes
            WHERE DATE(date_commande) = ?
            AND statut IN ('Confirmée', 'En préparation', 'Livrée')
        """, (date_jour,)).fetchone()

        graphique_ventes.append(float(montant_jour["montant"] or 0))

    stock_faible = [
        p for p in produits if int(p["quantite"] or 0) <= 5
    ]

    clients = db.execute("""
        SELECT nom_client, telephone, adresse,
        COUNT(*) AS nombre_commandes,
        SUM(total) AS total_achats
        FROM commandes
        GROUP BY telephone
        ORDER BY nombre_commandes DESC
    """).fetchall()

    paiements_attente = db.execute("""
        SELECT COUNT(*) AS nombre, COALESCE(SUM(total), 0) AS montant
        FROM commandes
        WHERE statut_paiement = 'En attente'
    """).fetchone()

    paiements_payes = db.execute("""
        SELECT COUNT(*) AS nombre, COALESCE(SUM(total), 0) AS montant
        FROM commandes
        WHERE statut_paiement = 'Payé'
    """).fetchone()

    paiements_refuses = db.execute("""
        SELECT COUNT(*) AS nombre
        FROM commandes
        WHERE statut_paiement = 'Refusé'
    """).fetchone()

    db.close()

    return render_template(
        "admin.html",
        produits=produits,
        commandes=commandes,
        avis=avis,
        clients=clients,
        total_commandes=total_commandes,
        commandes_attente=commandes_attente,
        commandes_confirmees=commandes_confirmees,
        commandes_annulees=commandes_annulees,
        chiffre_affaires=chiffre_affaires,
        stock_faible=stock_faible,
        paiements_attente=paiements_attente,
        paiements_payes=paiements_payes,
        paiements_refuses=paiements_refuses,
        graphique_labels=graphique_labels,
        graphique_ventes=graphique_ventes
    )


# ==========================================
# AJOUTER UN PRODUIT
# ==========================================

@app.route("/ajouter-produit", methods=["POST"])
@admin_requis
def ajouter_produit():
    nom = request.form.get("nom", "").strip()
    categorie = request.form.get("categorie", "").strip()
    description = request.form.get("description", "").strip()

    tailles = nettoyer_options(request.form.get("tailles", ""))
    couleurs = nettoyer_options(request.form.get("couleurs", ""))

    try:
        prix = float(request.form.get("prix", 0))
        quantite = int(request.form.get("quantite", 0))
        promotion = float(request.form.get("promotion", 0) or 0)
    except ValueError:
        flash("Vérifie les prix, stocks et promotions.", "error")
        return redirect(url_for("administration"))

    if (
        not nom or not categorie or prix < 0 or quantite < 0
        or not 0 <= promotion <= 100
    ):
        flash("Informations du produit invalides.", "error")
        return redirect(url_for("administration"))

    images = enregistrer_images(request.files.getlist("images"))
    image = images[0] if images else ""
    images_360 = enregistrer_images_360(request.files.getlist("images_360"))
    video = enregistrer_video(request.files.get("video"))

    db = connexion_db()

    db.execute("""
        INSERT INTO produits (
            nom, categorie, prix, image, images, images_360, video,
            quantite, promotion, date_debut, date_fin, actif,
            description, tailles, couleurs
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
    """, (
        nom, categorie, prix, image, json.dumps(images),
        json.dumps(images_360), video,
        quantite, promotion,
        request.form.get("date_debut") or None,
        request.form.get("date_fin") or None,
        description,
        json.dumps(tailles, ensure_ascii=False),
        json.dumps(couleurs, ensure_ascii=False)
    ))

    db.commit()
    db.close()

    flash("Produit ajouté avec succès !", "success")
    return redirect(url_for("administration"))


# ==========================================
# MODIFIER UN PRODUIT
# ==========================================

@app.route("/modifier-produit/<int:produit_id>", methods=["POST"])
@admin_requis
def modifier_produit(produit_id):
    produit = obtenir_produit(produit_id)

    if not produit:
        flash("Produit introuvable.", "error")
        return redirect(url_for("administration"))

    try:
        prix = float(request.form.get("prix", produit["prix"]))
        quantite = int(request.form.get("quantite", produit["quantite"]))
        promotion = float(request.form.get("promotion", 0) or 0)
    except ValueError:
        flash("Valeurs incorrectes.", "error")
        return redirect(url_for("administration"))

    if prix < 0 or quantite < 0 or not 0 <= promotion <= 100:
        flash("Prix, stock ou promotion invalide.", "error")
        return redirect(url_for("administration"))

    images = lire_options(produit["images"])
    nouvelles_images = enregistrer_images(request.files.getlist("images"))

    if nouvelles_images:
        images = (images + nouvelles_images)[:3]

    image = images[0] if images else produit["image"]

    images_360 = lire_options(produit["images_360"])
    nouvelles_images_360 = enregistrer_images_360(
        request.files.getlist("images_360")
    )
    supprimer_360 = request.form.get("supprimer_images_360") == "1"

    if nouvelles_images_360:
        supprimer_fichiers_360(images_360)
        images_360 = nouvelles_images_360
    elif supprimer_360 and images_360:
        supprimer_fichiers_360(images_360)
        images_360 = []

    description = request.form.get(
        "description", produit["description"] or ""
    ).strip()

    tailles = nettoyer_options(request.form.get("tailles", ""))
    couleurs = nettoyer_options(request.form.get("couleurs", ""))

    video = produit["video"]
    nouvelle_video = enregistrer_video(request.files.get("video"))

    if nouvelle_video:
        video = nouvelle_video

    db = connexion_db()

    db.execute("""
        UPDATE produits SET
        nom = ?, categorie = ?, prix = ?, image = ?,
        images = ?, images_360 = ?, video = ?, quantite = ?, promotion = ?,
        date_debut = ?, date_fin = ?, actif = ?, description = ?,
        tailles = ?, couleurs = ?
        WHERE id = ?
    """, (
        request.form.get("nom", produit["nom"]),
        request.form.get("categorie", produit["categorie"]),
        prix, image, json.dumps(images), json.dumps(images_360), video,
        quantite, promotion,
        request.form.get("date_debut") or None,
        request.form.get("date_fin") or None,
        int(request.form.get("actif", produit["actif"])),
        description,
        json.dumps(tailles, ensure_ascii=False),
        json.dumps(couleurs, ensure_ascii=False),
        produit_id
    ))

    db.commit()
    db.close()

    flash("Produit modifié avec succès !", "success")
    return redirect(url_for("administration"))


# ==========================================
# SUPPRIMER UN PRODUIT
# ==========================================

@app.route("/supprimer-produit/<int:produit_id>", methods=["POST"])
@admin_requis
def supprimer_produit(produit_id):
    produit = obtenir_produit(produit_id)
    if produit:
        supprimer_fichiers_360(lire_options(produit["images_360"]))

    db = connexion_db()

    # Les anciens avis restent conservés dans l'administration,
    # mais ne sont plus associés à un produit supprimé.
    db.execute("""
        UPDATE avis
        SET produit_id = NULL
        WHERE produit_id = ?
    """, (produit_id,))

    db.execute(
        "DELETE FROM produits WHERE id = ?",
        (produit_id,)
    )

    db.commit()
    db.close()

    flash("Produit supprimé.", "success")
    return redirect(url_for("administration"))


# ==========================================
# COMMANDER ET CHOISIR LE PAIEMENT
# ==========================================

@app.route("/commander", methods=["POST"])
def commander():
    nom = request.form.get("nom", "").strip()
    telephone = request.form.get("telephone", "").strip()
    adresse = request.form.get("adresse", "").strip()
    panier_json = request.form.get("panier", "[]")
    code = request.form.get("code_promo", "").strip().upper()

    moyen_paiement = request.form.get(
        "moyen_paiement", "Wave"
    ).strip()

    if not nom or not telephone or not adresse:
        flash("Remplis toutes les informations de livraison.", "error")
        return redirect(url_for("accueil"))

    if moyen_paiement not in MOYENS_PAIEMENT:
        flash("Moyen de paiement invalide.", "error")
        return redirect(url_for("accueil"))

    if code and code != CODE_PROMO:
        flash("Code promotionnel invalide. Vérifie ton code.", "error")
        return redirect(url_for("accueil"))

    try:
        panier = json.loads(panier_json)
    except (ValueError, TypeError):
        flash("Panier invalide.", "error")
        return redirect(url_for("accueil"))

    if not isinstance(panier, list) or not panier:
        flash("Ton panier est vide.", "error")
        return redirect(url_for("accueil"))

    db = connexion_db()
    articles = []
    sous_total_general = 0
    quantites = {}

    for ligne in panier:
        try:
            produit_id = int(ligne.get("id"))
            quantite = int(ligne.get("quantite", 1))
        except (ValueError, TypeError, AttributeError):
            db.close()
            flash("Article invalide.", "error")
            return redirect(url_for("accueil"))

        if quantite <= 0:
            db.close()
            flash("Quantité invalide.", "error")
            return redirect(url_for("accueil"))

        produit = db.execute(
            "SELECT * FROM produits WHERE id = ? AND actif = 1",
            (produit_id,)
        ).fetchone()

        if not produit:
            db.close()
            flash("Un produit n'est plus disponible.", "error")
            return redirect(url_for("accueil"))

        tailles_disponibles = lire_options(produit["tailles"])
        couleurs_disponibles = lire_options(produit["couleurs"])

        taille = str(ligne.get("taille", "")).strip()
        couleur = str(ligne.get("couleur", "")).strip()

        if tailles_disponibles and taille not in tailles_disponibles:
            db.close()
            flash(f"Choisis une taille valide pour {produit['nom']}.", "error")
            return redirect(url_for("accueil"))

        if couleurs_disponibles and couleur not in couleurs_disponibles:
            db.close()
            flash(f"Choisis une couleur valide pour {produit['nom']}.", "error")
            return redirect(url_for("accueil"))

        prix = calculer_prix(produit)
        sous_total = prix * quantite
        sous_total_general += sous_total

        quantites[produit_id] = quantites.get(produit_id, 0) + quantite

        articles.append({
            "id": produit_id,
            "nom": produit["nom"],
            "quantite": quantite,
            "prix": prix,
            "sous_total": sous_total,
            "taille": taille,
            "couleur": couleur
        })

    # Vérification du stock
    for produit_id, quantite in quantites.items():
        produit = db.execute(
            "SELECT quantite FROM produits WHERE id = ?",
            (produit_id,)
        ).fetchone()

        if not produit or produit["quantite"] < quantite:
            db.close()
            flash("Stock insuffisant.", "error")
            return redirect(url_for("accueil"))

    sous_total_general = round(sous_total_general, 2)

    remise = 0

    if code == CODE_PROMO:
        remise = round(
            sous_total_general * TAUX_REMISE / 100,
            2
        )

    total = round(max(0, sous_total_general - remise), 2)

    curseur = db.execute("""
        INSERT INTO commandes (
            nom_client, telephone, adresse,
            produits, total, statut,
            moyen_paiement, statut_paiement
        )
        VALUES (?, ?, ?, ?, ?, 'En attente', ?, 'En attente')
    """, (
        nom, telephone, adresse,
        json.dumps(articles, ensure_ascii=False),
        total, moyen_paiement
    ))

    commande_id = curseur.lastrowid

    for produit_id, quantite in quantites.items():
        db.execute("""
            UPDATE produits
            SET quantite = quantite - ?,
                ventes = ventes + ?
            WHERE id = ?
        """, (quantite, quantite, produit_id))

    db.commit()
    db.close()

    lignes_articles = []

    for article in articles:
        ligne = f"- {article['nom']} x{article['quantite']}"

        if article["taille"]:
            ligne += f"\n  Taille/Pointure : {article['taille']}"

        if article["couleur"]:
            ligne += f"\n  Couleur : {article['couleur']}"

        ligne += f"\n  Prix : {article['sous_total']:.0f} FCFA"
        lignes_articles.append(ligne)

    lignes = "\n".join(lignes_articles)

    message_remise = ""

    if remise > 0:
        message_remise = (
            f"Sous-total : {sous_total_general:.0f} FCFA\n"
            f"Code promotionnel : {code}\n"
            f"Réduction ({TAUX_REMISE} %) : -{remise:.0f} FCFA\n"
        )

    message = (
        f"Bonjour RIO STORE !\n"
        f"Commande numéro : #{commande_id}\n"
        f"Client : {nom}\n"
        f"Téléphone : {telephone}\n"
        f"Adresse : {adresse}\n\n"
        f"Produits :\n{lignes}\n\n"
        f"{message_remise}"
        f"Total à payer : {total:.0f} FCFA\n"
        f"Moyen de paiement choisi : {moyen_paiement}\n"
        f"Numéro de paiement : +{NUMERO_PAIEMENT}\n"
        f"Statut du paiement : En attente de vérification\n\n"
        f"Merci de vérifier le paiement avant confirmation."
    )

    lien = f"https://wa.me/{NUMERO_WHATSAPP}?text={quote(message)}"

    return redirect(lien)


# ==========================================
# MODIFIER LE STATUT DU PAIEMENT
# ==========================================

@app.route("/modifier-paiement/<int:commande_id>", methods=["POST"])
@admin_requis
def modifier_paiement(commande_id):
    statut_paiement = request.form.get("statut_paiement", "")
    reference = request.form.get("reference_paiement", "").strip()

    if statut_paiement not in STATUTS_PAIEMENT:
        flash("Statut de paiement invalide.", "error")
        return redirect(url_for("administration"))

    db = connexion_db()

    commande = db.execute(
        "SELECT * FROM commandes WHERE id = ?",
        (commande_id,)
    ).fetchone()

    if not commande:
        db.close()
        flash("Commande introuvable.", "error")
        return redirect(url_for("administration"))

    db.execute("""
        UPDATE commandes
        SET statut_paiement = ?, reference_paiement = ?
        WHERE id = ?
    """, (statut_paiement, reference or None, commande_id))

    db.commit()
    db.close()

    flash(f"Paiement de la commande #{commande_id} mis à jour.", "success")
    return redirect(url_for("administration"))


# ==========================================
# SUIVI DES COMMANDES
# ==========================================

@app.route("/suivi", methods=["GET", "POST"])
def suivi_commande():
    commande = None
    numero_saisi = ""
    telephone_saisi = ""

    if request.method == "POST":
        numero_saisi = request.form.get(
            "numero",
            request.form.get("commande_id", "")
        ).strip().lstrip("#")

        telephone_saisi = request.form.get("telephone", "").strip()

        if not numero_saisi.isdigit() or not telephone_saisi:
            flash("Entre un numéro de commande et un téléphone valides.", "error")
        else:
            db = connexion_db()

            commande = db.execute("""
                SELECT * FROM commandes
                WHERE id = ?
            """, (int(numero_saisi),)).fetchone()

            db.close()

            if commande:
                telephone_commande = normaliser_telephone(
                    commande["telephone"]
                )
                telephone_client = normaliser_telephone(
                    telephone_saisi
                )

                numeros_correspondants = (
                    telephone_commande == telephone_client
                    or telephone_commande.endswith(telephone_client)
                    or telephone_client.endswith(telephone_commande)
                )

                if not numeros_correspondants:
                    commande = None

            if not commande:
                flash(
                    "Commande introuvable. Vérifie le numéro et le téléphone utilisés lors de la commande.",
                    "error"
                )

    articles_commande = []

    if commande:
        try:
            articles_commande = json.loads(
                commande["produits"] or "[]"
            )
            if not isinstance(articles_commande, list):
                articles_commande = []
        except (ValueError, TypeError):
            articles_commande = []

    return render_template(
        "suivi.html",
        commande=commande,
        articles_commande=articles_commande,
        numero_saisi=numero_saisi,
        telephone_saisi=telephone_saisi
    )


# ==========================================
# MODIFIER LE STATUT D'UNE COMMANDE
# ==========================================

@app.route("/modifier-statut-commande/<int:commande_id>", methods=["POST"])
@admin_requis
def modifier_statut_commande(commande_id):
    statut = request.form.get("statut", "")

    statuts_valides = [
        "En attente",
        "Confirmée",
        "En préparation",
        "Livrée",
        "Annulée"
    ]

    if statut not in statuts_valides:
        flash("Statut invalide.", "error")
        return redirect(url_for("administration"))

    db = connexion_db()

    commande = db.execute(
        "SELECT * FROM commandes WHERE id = ?",
        (commande_id,)
    ).fetchone()

    if commande:
        ancien = commande["statut"]

        try:
            articles = json.loads(commande["produits"] or "[]")
        except (ValueError, TypeError):
            articles = []

        if ancien != "Annulée" and statut == "Annulée":
            for article in articles:
                db.execute("""
                    UPDATE produits
                    SET quantite = quantite + ?,
                        ventes = MAX(0, ventes - ?)
                    WHERE id = ?
                """, (
                    article["quantite"],
                    article["quantite"],
                    article["id"]
                ))

        elif ancien == "Annulée" and statut != "Annulée":
            stock_insuffisant = False

            for article in articles:
                produit = db.execute(
                    "SELECT quantite FROM produits WHERE id = ?",
                    (article["id"],)
                ).fetchone()

                if not produit or produit["quantite"] < article["quantite"]:
                    stock_insuffisant = True
                    break

            if stock_insuffisant:
                db.close()
                flash(
                    "Stock insuffisant pour réactiver cette commande.",
                    "error"
                )
                return redirect(url_for("administration"))

            for article in articles:
                db.execute("""
                    UPDATE produits
                    SET quantite = quantite - ?,
                        ventes = ventes + ?
                    WHERE id = ?
                """, (
                    article["quantite"],
                    article["quantite"],
                    article["id"]
                ))

        db.execute(
            "UPDATE commandes SET statut = ? WHERE id = ?",
            (statut, commande_id)
        )

    db.commit()
    db.close()

    flash("Statut de commande mis à jour.", "success")
    return redirect(url_for("administration"))


# ==========================================
# AVIS CLIENTS : UN AVIS PAR PRODUIT
# ==========================================

@app.route("/ajouter-avis", methods=["POST"])
def ajouter_avis():
    nom = (
        request.form.get("nom")
        or request.form.get("nom_client")
        or ""
    ).strip()

    commentaire = request.form.get("commentaire", "").strip()

    # Le formulaire doit transmettre l'identifiant du produit.
    produit_id_saisi = request.form.get("produit_id", "").strip()

    try:
        produit_id = int(produit_id_saisi)
    except (ValueError, TypeError):
        produit_id = None

    try:
        note = int(request.form.get("note", 5))
    except (ValueError, TypeError):
        flash("La note doit être comprise entre 1 et 5 étoiles.", "error")
        return redirect(url_for("accueil"))

    if (
        not nom
        or not commentaire
        or not 1 <= note <= 5
        or len(nom) > 80
        or len(commentaire) > 1000
    ):
        flash("Vérifie les informations de ton avis.", "error")
        return redirect(url_for("accueil"))

    if produit_id is None:
        flash(
            "Sélectionne le produit concerné par ton avis.",
            "error"
        )
        return redirect(url_for("accueil"))

    db = connexion_db()

    produit = db.execute("""
        SELECT id, nom
        FROM produits
        WHERE id = ? AND actif = 1
    """, (produit_id,)).fetchone()

    if not produit:
        db.close()
        flash("Le produit choisi est introuvable ou indisponible.", "error")
        return redirect(url_for("accueil"))

    # Le nom du produit vient de la base de données,
    # et non d'une valeur envoyée par le navigateur.
    db.execute("""
        INSERT INTO avis (
            nom_client,
            nom_produit,
            produit_id,
            note,
            commentaire,
            statut
        )
        VALUES (?, ?, ?, ?, ?, 'En attente')
    """, (
        nom,
        produit["nom"],
        produit["id"],
        note,
        commentaire
    ))

    db.commit()
    db.close()

    flash(
        "Merci ! Ton avis sur ce produit sera vérifié avant publication.",
        "success"
    )

    return redirect(url_for("accueil"))


@app.route("/modifier-avis/<int:avis_id>", methods=["POST"])
@admin_requis
def modifier_avis(avis_id):
    statut_demande = request.form.get("statut", "").strip()
    statut = normaliser_statut_avis(statut_demande)

    statuts_valides = [
        "En attente",
        "Publie",
        "Refuse",
        "Masque"
    ]

    if statut not in statuts_valides:
        flash("Statut invalide.", "error")
        return redirect(url_for("administration"))

    db = connexion_db()

    avis_existant = db.execute(
        "SELECT id FROM avis WHERE id = ?",
        (avis_id,)
    ).fetchone()

    if not avis_existant:
        db.close()
        flash("Avis introuvable.", "error")
        return redirect(url_for("administration"))

    db.execute(
        "UPDATE avis SET statut = ? WHERE id = ?",
        (statut, avis_id)
    )

    db.commit()
    db.close()

    flash("Avis mis à jour.", "success")
    return redirect(url_for("administration"))


# ==========================================
# SUPPRIMER DEFINITIVEMENT UN AVIS
# ==========================================

@app.route("/supprimer-avis/<int:avis_id>", methods=["POST"])
@admin_requis
def supprimer_avis(avis_id):
    db = connexion_db()

    avis_existant = db.execute(
        "SELECT id FROM avis WHERE id = ?",
        (avis_id,)
    ).fetchone()

    if not avis_existant:
        db.close()
        flash("Avis introuvable.", "error")
        return redirect(url_for("administration"))

    db.execute(
        "DELETE FROM avis WHERE id = ?",
        (avis_id,)
    )

    db.commit()
    db.close()

    flash("Avis supprimé définitivement.", "success")
    return redirect(url_for("administration"))


# ==========================================
# PAGE STOCKS
# ==========================================

@app.route("/stocks")
@admin_requis
def stocks():
    db = connexion_db() 
    produits = db.execute("""
        SELECT * FROM produits
        ORDER BY quantite ASC
    """).fetchall()

    db.close()

    return render_template("stocks.html", produits=produits)


# ==========================================
# LANCEMENT DU SITE
# ==========================================

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=True
    )