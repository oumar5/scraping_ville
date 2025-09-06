import pandas as pd
import requests
from bs4 import BeautifulSoup
import unicodedata
import re
import time
import random

def slugify(text):
    """
    Convertit une chaîne de caractères en un format "slug" pour les URLs.
    """
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('utf-8')
    text = re.sub(r'[^\w\s-]', '', text).strip().lower()
    text = re.sub(r'[-\s]+', '-', text)
    return text

def extract_notes_with_beautifulsoup(html_content):
    """
    Extrait les notes de la table "tablonotes" en utilisant Beautiful Soup.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Rechercher la table avec l'id "tablonotes"
    table = soup.find('table', {'id': 'tablonotes'})
    
    if not table:
        return None
    
    notes = {}
    rows = table.find_all('tr')
    
    for row in rows:
        th = row.find('th')
        td = row.find('td')
        
        if th and td:
            critere = th.get_text(strip=True)
            note = td.get_text(strip=True)
            if critere and note:
                notes[critere] = note
    
    return notes if notes else None

def scrape_ville_ideale_with_beautifulsoup(url, session):
    """
    Scrape les données en utilisant Beautiful Soup avec contournement de blocage IP.
    """
    # Liste de User-Agents pour rotation
    user_agents = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    ]
    
    # Headers pour simuler un navigateur réel
    headers = {
        'User-Agent': random.choice(user_agents),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none'
    }
    
    try:
        # Délai aléatoire entre 1 et 3 secondes pour éviter la détection
        time.sleep(random.uniform(1, 3))
        
        response = session.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"  Erreur lors de la requête HTTP : {e}")
        return None

    notes = extract_notes_with_beautifulsoup(response.text)
    
    if not notes:
        print("  Tableau des notes non trouvé ou vide.")
        return None
        
    return notes

# Test avec Paris
print("Test de scraping avec Paris...")
print("=" * 50)

# Création d'une session
session = requests.Session()

# Données de test pour Paris
nom_commune = "antony"
code_insee = "92002"  # Code INSEE de Paris

nom_slug = slugify(nom_commune)
url = f"https://www.ville-ideale.fr/{nom_slug}_{code_insee}"

print(f"Ville : {nom_commune}")
print(f"Code INSEE : {code_insee}")
print(f"URL : {url}")
print("-" * 30)

# Test du scraping
donnees_notes = scrape_ville_ideale_with_beautifulsoup(url, session)

if donnees_notes:
    print("✅ Scraping réussi ! Notes obtenues :")
    for critere, note in donnees_notes.items():
        print(f"  - {critere}: {note}")
    
    # Test de sauvegarde dans un DataFrame
    print("\n📊 Test de sauvegarde dans un DataFrame...")
    df_test = pd.DataFrame({
        'Nom_de_la_commune': [nom_commune],
        'Code_commune_INSEE': [code_insee]
    })
    
    # Ajouter les colonnes de notes
    for critere, note in donnees_notes.items():
        df_test[critere] = note
    
    # Sauvegarder le test
    df_test.to_csv('test_paris_resultat.csv', sep=';', index=False, encoding='latin-1')
    print("✅ Fichier de test sauvegardé : 'test_paris_resultat.csv'")
    
    print("\n📋 Aperçu du DataFrame :")
    print(df_test.to_string(index=False))
    
else:
    print("❌ Échec du scraping pour Paris")

# Fermeture de la session
session.close()
print("\n🔚 Test terminé !")