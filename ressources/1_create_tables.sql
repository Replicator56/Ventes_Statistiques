-- Sélectionner la base de données
USE Ventes;

-- 1. Supprimer la table Ventes si elle existe (clé étrangère dépend de Clients)
IF OBJECT_ID('Ventes', 'U') IS NOT NULL
    DROP TABLE Ventes;

-- 2. Supprimer la table Clients si elle existe
IF OBJECT_ID('Clients', 'U') IS NOT NULL
    DROP TABLE Clients;

-- 3. Recréation de la table Clients
CREATE TABLE Clients (
    ClientID INT IDENTITY(1,1) PRIMARY KEY,
    Nom NVARCHAR(100) NOT NULL,
    Email NVARCHAR(200) NOT NULL,
    Categorie NVARCHAR(50) NOT NULL CHECK (Categorie IN ('Standard','Premium','VIP'))
);

-- 4. Recréation de la table Ventes
CREATE TABLE Ventes (
    VenteID INT PRIMARY KEY,
    ClientID INT NOT NULL,
    Produit NVARCHAR(100) NOT NULL,
    Quantite INT NOT NULL CHECK (Quantite > 0),
    PrixUnitaire DECIMAL(10,2) NOT NULL CHECK (PrixUnitaire >= 0),
    DateVente DATE NOT NULL,
    CONSTRAINT FK_Ventes_Clients FOREIGN KEY (ClientID) REFERENCES Clients(ClientID)
);
