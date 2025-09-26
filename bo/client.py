class Client:
    def __init__(self, client_id, nom, email, categorie):
        self.id = client_id
        self.nom = nom
        self.email = email if "@" in email else "EMAIL_INVALIDE"
        self.categorie = categorie
        self.ventes = []

    def ajouter_vente(self, vente):
        self.ventes.append(vente)

    def total_ventes(self):
        total = sum(v.montant() for v in self.ventes)

        # Application des règles de remise
        if self.categorie == "Premium":
            total *= 0.95
        elif self.categorie == "VIP" and total > 500:
            total *= 0.90

        return round(total, 2)
