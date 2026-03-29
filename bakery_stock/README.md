# Application de gestion de stock pour boulangerie/pâtisserie

Cette application Django couvre:
- Achats d'approvisionnements (fournisseurs, commandes d'achat, lignes)
- Gestion de stock matières premières et produits finis
- Gestion des ventes (API de création de vente avec décrément de stock)
- Tableau de bord KPI (CA du jour, tickets, produits actifs)
- Campagnes marketing avec ROI

## Lancer le projet

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Accès:
- Dashboard: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`

## API de vente

`POST /api/sales/`

```json
{
  "payment_mode": "card",
  "lines": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 3, "quantity": 1}
  ]
}
```
