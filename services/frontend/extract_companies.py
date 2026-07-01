#!/usr/bin/env python3
"""
Script pour extraire les domaines d'entreprise des emails OOO
et créer une liste de territoires (clients IBM)
"""

import os
import email
import re
from email import policy
from collections import defaultdict
from pathlib import Path

# Mapping des domaines vers les noms d'entreprise
DOMAIN_TO_COMPANY = {
    'capgemini.com': 'Capgemini',
    'bnpparibas.com': 'BNP Paribas',
    'bnpparibas.net': 'BNP Paribas',
    'fnacdarty.com': 'Fnac Darty',
    'sonepar.com': 'Sonepar',
    'lactalis.com': 'Lactalis',
    'orange.com': 'Orange',
    'orange.fr': 'Orange',
    'carrefour.com': 'Carrefour',
    'total.com': 'TotalEnergies',
    'totalenergies.com': 'TotalEnergies',
    'airfrance.fr': 'Air France',
    'airfrance-klm.com': 'Air France-KLM',
    'renault.com': 'Renault',
    'psa-peugeot-citroen.com': 'Stellantis',
    'stellantis.com': 'Stellantis',
    'schneider-electric.com': 'Schneider Electric',
    'veolia.com': 'Veolia',
    'engie.com': 'Engie',
    'edf.fr': 'EDF',
    'thalesgroup.com': 'Thales',
    'safran.com': 'Safran',
    'atos.net': 'Atos',
    'dassault-aviation.com': 'Dassault Aviation',
    'airbus.com': 'Airbus',
    'michelin.com': 'Michelin',
    'loreal.com': "L'Oréal",
    'lvmh.com': 'LVMH',
    'danone.com': 'Danone',
    'sanofi.com': 'Sanofi',
    'axa.com': 'AXA',
    'bnpparibascardif.com': 'BNP Paribas Cardif',
    'societegenerale.com': 'Société Générale',
    'credit-agricole.fr': 'Crédit Agricole',
    'groupama.com': 'Groupama',
    'laposte.fr': 'La Poste',
    'sncf.fr': 'SNCF',
    'ratp.fr': 'RATP',
}

def extract_email_from_string(email_str):
    """Extrait l'adresse email d'une chaîne 'Name <email@domain.com>'"""
    match = re.search(r'<([^>]+)>', email_str)
    if match:
        return match.group(1)
    # Si pas de <>, essayer de trouver un email directement
    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', email_str)
    if match:
        return match.group(0)
    return None

def extract_domain(email_addr):
    """Extrait le domaine d'une adresse email"""
    if '@' in email_addr:
        return email_addr.split('@')[1].lower()
    return None

def parse_eml_files(directory):
    """Parse tous les fichiers .eml et extrait les domaines"""
    domains = defaultdict(list)
    
    eml_dir = Path(directory)
    if not eml_dir.exists():
        print(f"Erreur: Le répertoire {directory} n'existe pas")
        return domains
    
    for eml_file in eml_dir.glob('*.eml'):
        try:
            with open(eml_file, 'rb') as f:
                msg = email.message_from_binary_file(f, policy=policy.default)
            
            # Extraire l'expéditeur
            from_header = msg.get('from', '')
            if from_header:
                email_addr = extract_email_from_string(from_header)
                if email_addr:
                    domain = extract_domain(email_addr)
                    if domain and domain != 'ibm.com':  # Exclure IBM
                        domains[domain].append({
                            'email': email_addr,
                            'name': from_header.split('<')[0].strip().replace('"', ''),
                            'file': eml_file.name
                        })
        except Exception as e:
            print(f"Erreur lors du parsing de {eml_file.name}: {e}")
    
    return domains

def generate_companies_json(domains):
    """Génère un JSON avec les entreprises et leurs contacts"""
    companies = []
    company_id = 1
    
    for domain, contacts in sorted(domains.items()):
        company_name = DOMAIN_TO_COMPANY.get(domain, domain.split('.')[0].title())
        
        companies.append({
            'id': company_id,
            'name': company_name,
            'domain': domain,
            'contact_count': len(contacts),
            'contacts': contacts[:5]  # Limiter à 5 contacts par entreprise pour l'exemple
        })
        company_id += 1
    
    return companies

if __name__ == '__main__':
    import json
    
    # Chemin vers les emails OOO
    eml_directory = '../outlookserver/data/vincent.gautier@ibm.com/ooo_emails'
    
    print("Extraction des domaines d'entreprise depuis les emails OOO...")
    domains = parse_eml_files(eml_directory)
    
    print(f"\nNombre de domaines uniques trouvés: {len(domains)}")
    print("\nDomaines extraits:")
    for domain, contacts in sorted(domains.items(), key=lambda x: len(x[1]), reverse=True):
        print(f"  - {domain}: {len(contacts)} contacts")
    
    # Générer le JSON des entreprises
    companies = generate_companies_json(domains)
    
    # Sauvegarder dans un fichier
    output_file = 'data/companies.json'
    os.makedirs('data', exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(companies, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Fichier {output_file} créé avec {len(companies)} entreprises")

# Made with Bob
