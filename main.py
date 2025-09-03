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

# Lecture du fichier CSV
try:
    df = pd.read_csv('019HexaSmal.csv', delimiter=';', encoding='latin-1')
    df = df.rename(columns={'#Code_commune_INSEE': 'Code_commune_INSEE'})
except FileNotFoundError:
    print("Le fichier '019HexaSmal.csv' n'a pas été trouvé.")
    exit()

# Initialiser les colonnes pour les notes si elles n'existent pas
colonnes_notes = ['Sécurité', 'Éducation', 'Hobbies', 'Environnement', 'Praticité', 'Note_Globale']
for col in colonnes_notes:
    if col not in df.columns:
        df[col] = None

# Création d'une session pour maintenir les cookies et connexions
session = requests.Session()

# Compteur pour suivre le progrès
total_villes = len(df)
villes_traitees = 0

# Boucle sur toutes les villes
for index, row in df.iterrows():
    villes_traitees += 1
    code_insee = str(row['Code_commune_INSEE']).zfill(5)
    nom_commune = row['Nom_de_la_commune']
    
    nom_slug = slugify(nom_commune)
    url = f"https://www.ville-ideale.fr/{nom_slug}_{code_insee}"
    
    print(f"[{villes_traitees}/{total_villes}] Scraping de : {nom_commune} ({url})")
    
    donnees_notes = scrape_ville_ideale_with_beautifulsoup(url, session)
    
    if donnees_notes:
        print("  Notes obtenues :")
        # Sauvegarder les notes dans le DataFrame
        for critere, note in donnees_notes.items():
            if critere in colonnes_notes:
                df.at[index, critere] = note
            print(f"    - {critere}: {note}")
        
        # Sauvegarder le CSV après chaque ville réussie
        df.to_csv('019HexaSmal_avec_notes.csv', sep=';', index=False, encoding='latin-1')
    else:
        print("  Aucune donnée de notation n'a pu être extraite.")
    
    print("-" * 30)
    
    # Sauvegarde périodique tous les 10 villes
    if villes_traitees % 10 == 0:
        df.to_csv('019HexaSmal_avec_notes.csv', sep=';', index=False, encoding='latin-1')
        print(f"  Sauvegarde intermédiaire effectuée ({villes_traitees} villes traitées)")

# Sauvegarde finale
df.to_csv('019HexaSmal_avec_notes.csv', sep=';', index=False, encoding='latin-1')
print(f"\nTraitement terminé ! Fichier sauvegardé : '019HexaSmal_avec_notes.csv'")
print(f"Total des villes traitées : {villes_traitees}")

# Fermeture de la session
session.close()