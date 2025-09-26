# bo/vente.py
from datetime import datetime


class Vente:
    def __init__(self, id, client_id, produit, quantite, prix_unitaire, date_vente):
        self.id = id
        self.client_id = client_id
        # Mise en majuscule de la première lettre du produit
        self.produit = produit.capitalize() if produit else produit
        self.quantite = quantite
        self.prix_unitaire = float(prix_unitaire)

        # Conversion de date_vente en datetime si c'est une string
        if isinstance(date_vente, str):
            try:
                self.date_vente = datetime.strptime(date_vente, "%Y-%m-%d")
            except ValueError:
                # Valeur invalide → None
                self.date_vente = None
        else:
            self.date_vente = date_vente

    def montant(self):
        """Calcule le montant total de cette vente (quantité x prix unitaire)"""
        return round(self.quantite * self.prix_unitaire, 2)
