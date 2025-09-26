import csv
from collections import defaultdict
from datetime import datetime
from io import StringIO, BytesIO

import pyodbc
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for

# Import des Business Objects
from bo.client import Client
from bo.vente import Vente

app = Flask(__name__)

# -------------------------
# Connexion SQL Server
# -------------------------
conn = pyodbc.connect(
    'DRIVER={SQL Server};'
    'SERVER=localhost;'
    'DATABASE=Ventes;'
    'UID=sa;'
    'PWD=Pa$$w0rd'
)
cursor = conn.cursor()


# -------------------------
# Chargement depuis SQL
# -------------------------
def load_data():
    # Récupérer clients et ventes
    cursor.execute("SELECT * FROM Clients")
    clients_sql = cursor.fetchall()
    cursor.execute("SELECT * FROM Ventes")
    ventes_sql = cursor.fetchall()

    # Créer objets BO
    clients = [Client(c.ClientID, c.Nom, c.Email, c.Categorie) for c in clients_sql]
    ventes = [Vente(v.VenteID, v.ClientID, v.Produit, v.Quantite, float(v.PrixUnitaire), v.DateVente) for v in ventes_sql]

    # Créer dictionnaire clients et rattacher ventes
    clients_dict = {c.id: c for c in clients}
    for v in ventes:
        if v.client_id in clients_dict:
            clients_dict[v.client_id].ajouter_vente(v)

    return clients_dict, ventes


# -------------------------
# Routes Flask
# -------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/clients")
def route_clients():
    clients_dict, _ = load_data()
    return render_template("clients.html", clients=clients_dict.values())


@app.route("/ventes/<int:client_id>")
def route_ventes(client_id):
    clients_dict, _ = load_data()
    client = clients_dict.get(client_id)
    if not client:
        return "Client introuvable", 404
    return render_template("ventes.html", client=client, ventes=client.ventes)


@app.route("/stats")
def route_stats():
    clients_dict, ventes = load_data()
    clients = list(clients_dict.values())

    # --- Chiffre d'affaires global ---
    chiffre_affaires = sum(v.montant() for v in ventes)

    # --- Produit le plus vendu ---
    produits = defaultdict(int)
    for v in ventes:
        produits[v.produit] += v.quantite
    produit_plus_vendu = max(produits.items(), key=lambda x: x[1]) if produits else ("-", 0)

    # --- Client le plus dépensier ---
    client_plus_depense = max(clients, key=lambda c: c.total_ventes()) if clients else None

    # --- Répartition par catégorie ---
    repartition_cat = defaultdict(int)
    for c in clients:
        repartition_cat[c.categorie] += 1

    # --- CA par mois ---
    ca_par_mois = defaultdict(float)
    for v in ventes:
        if isinstance(v.date_vente, str):
            try:
                date_obj = datetime.strptime(v.date_vente, "%Y-%m-%d")
            except ValueError:
                continue
        else:
            date_obj = v.date_vente
        month = date_obj.strftime("%Y-%m")
        ca_par_mois[month] += v.montant()

    return render_template(
        "stats.html",
        chiffre_affaires=round(chiffre_affaires, 2),
        produit_plus_vendu=produit_plus_vendu,
        client_plus_depense=client_plus_depense,
        repartition_cat=dict(repartition_cat),
        ca_par_mois=dict(ca_par_mois)
    )


# -------------------------
# Formulaires pour ajouter
# -------------------------
@app.route("/add_client", methods=["GET", "POST"])
def add_client():
    if request.method == "POST":
        nom = request.form["nom"]
        email = request.form["email"]
        categorie = request.form["categorie"]

        # Insertion SQL
        cursor.execute("INSERT INTO Clients (Nom, Email, Categorie) VALUES (?, ?, ?)", (nom, email, categorie))
        conn.commit()
        return redirect(url_for("route_clients"))

    return render_template("add_client.html")


@app.route("/add_vente", methods=["GET", "POST"])
def add_vente():
    clients_dict, _ = load_data()
    if request.method == "POST":
        client_id = int(request.form["client_id"])
        produit = request.form["produit"].capitalize()
        quantite = int(request.form["quantite"])
        prix = float(request.form["prix"])
        datevente = datetime.strptime(request.form["datevente"], "%Y-%m-%d")

        # Insertion SQL
        cursor.execute(
            "INSERT INTO Ventes (ClientID, Produit, Quantite, PrixUnitaire, DateVente) VALUES (?, ?, ?, ?, ?)",
            (client_id, produit, quantite, prix, datevente)
        )
        conn.commit()
        return redirect(url_for("route_ventes", client_id=client_id))

    return render_template("add_vente.html", clients=clients_dict.values())


# -------------------------
# Export CSV / JSON
# -------------------------
@app.route("/export/csv")
def export_csv():
    _, ventes = load_data()
    si = StringIO()
    writer = csv.writer(si)
    writer.writerow(["VenteID", "ClientID", "Produit", "Quantite", "PrixUnitaire", "DateVente"])
    for v in ventes:
        writer.writerow([v.id, v.client_id, v.produit, v.quantite, v.prix_unitaire, v.date_vente.strftime("%Y-%m-%d")])

    output = BytesIO()
    output.write(si.getvalue().encode("utf-8"))
    output.seek(0)
    return send_file(output, mimetype="text/csv", download_name="ventes_corrigees.csv", as_attachment=True)


@app.route("/export/json")
def export_json():
    _, ventes = load_data()
    ventes_dict = [
        {
            "VenteID": v.id,
            "ClientID": v.client_id,
            "Produit": v.produit,
            "Quantite": v.quantite,
            "PrixUnitaire": v.prix_unitaire,
            "DateVente": v.date_vente.strftime("%Y-%m-%d")
        }
        for v in ventes
    ]
    return jsonify(ventes_dict)


# -------------------------
# Lancer Flask
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
