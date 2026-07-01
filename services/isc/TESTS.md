# Tests de l'API Mock Salesforce

## Résultats des Tests de Validation

### ✅ Test 1: Initialisation de la base de données
- **Base de données créée**: `data/contacts.duckdb` (1.3 MB)
- **Contacts créés**: 174 contacts uniques
- **Source**: Fichiers `.eml` depuis `../outlookserver/data/vincent.gautier@ibm.com/ooo_emails/`

### ✅ Test 2: Health Check
```bash
curl http://127.0.0.1:8001/health
```
**Résultat:**
```json
{
  "status": "ok",
  "database": "connected",
  "contacts_count": 174
}
```

### ✅ Test 3: Query - Tous les contacts
```bash
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact"
```
**Résultat:**
- Total: 174 contacts
- Exemples:
  - Mail Delivery Subsystem (mailer-daemon@googlemail.com)
  - Mail Delivery System (postmaster@capgemini.com)
  - MOULINOU, Marion (marion.moulinou@capgemini.com)

### ✅ Test 4: Query - Recherche par domaine email
```bash
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20WHERE%20Email%20LIKE%20'%25@cgi.com'"
```
**Résultat:**
- Found: 10 contacts from CGI
- Exemples:
  - PEZON, Anaïs (anais.pezon@cgi.com)
  - BAUDE, Christine (christine.baude@cgi.com)
  - Griffiths, Alan (Energy & Utilities) (alan.griffiths@cgi.com)

### ✅ Test 5: PATCH - Mise à jour d'un contact
```bash
# Récupérer un ID de contact
CONTACT_ID="0031DAF29F6C0EE"

# Mettre à jour le contact
curl -X PATCH "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/$CONTACT_ID" \
  -H "Content-Type: application/json" \
  -d '{"Title": "Chief Technology Officer", "Phone": "+1-555-999-1234"}'

# Vérifier la mise à jour
curl "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/$CONTACT_ID"
```
**Résultat:**
```json
{
  "attributes": {
    "type": "Contact",
    "url": "/services/data/v58.0/sobjects/Contact/0031DAF29F6C0EE"
  },
  "Id": "0031DAF29F6C0EE",
  "FirstName": "Mail",
  "LastName": "Delivery Subsystem",
  "Email": "mailer-daemon@googlemail.com",
  "Title": "Chief Technology Officer",
  "Phone": "+1-555-999-1234"
}
```
✅ **Title** mis à jour: "VP" → "Chief Technology Officer"
✅ **Phone** mis à jour: "+1-555-392-2188" → "+1-555-999-1234"

### ✅ Test 6: GET - Récupération d'un contact par ID
```bash
curl "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/0031DAF29F6C0EE"
```
**Résultat:** Contact retourné avec tous les champs

## Statistiques de la Base de Données

- **Nombre total de contacts**: 174
- **Domaines représentés**: 
  - @cgi.com: 10 contacts
  - @capgemini.com: Multiple contacts
  - @googlemail.com, @scalian.com, etc.
- **Champs générés**:
  - IDs Salesforce au format `003XXXXXXXXXXXX`
  - Titres: Consultant, Director, Manager, Senior Consultant, VP
  - Téléphones: Format +1-555-XXX-XXXX

## Exemples de Contacts Créés

| FirstName | LastName | Email | Title | Phone |
|-----------|----------|-------|-------|-------|
| Mail | Delivery Subsystem | mailer-daemon@googlemail.com | VP | +1-555-392-2188 |
| Mail | Delivery System | postmaster@capgemini.com | Manager | +1-555-490-4626 |
| MOULINOU | Marion | marion.moulinou@capgemini.com | Manager | +1-555-739-4792 |
| Griffiths | Alan (Energy & Utilities) | alan.griffiths@cgi.com | Consultant | +1-555-XXX-XXXX |

## Conclusion

✅ **Tous les tests sont réussis**
- L'API mock Salesforce est pleinement fonctionnelle
- La base DuckDB persiste correctement les données
- Les endpoints respectent le format Salesforce REST API
- Les mises à jour sont persistées et vérifiables
- L'intégration avec les emails mockés fonctionne parfaitement

## Commandes de Test Rapide

```bash
# Démarrer l'API
cd services/isc
./run.sh

# Dans un autre terminal
# Test health
curl http://127.0.0.1:8001/health | jq

# Test query
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20LIMIT%205" | jq

# Test update
curl -X PATCH "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/{ID}" \
  -H "Content-Type: application/json" \
  -d '{"Title": "New Title"}'