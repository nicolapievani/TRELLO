# 26/11/2025: Prima versione caricata

import requests
from datetime import datetime, timezone
import os
import configparser

def leggi_DataRoot():
    # Ottieni la cartella dove si trova lo script
    base_dir = os.path.dirname(os.path.abspath(__file__))
    cfg_path = os.path.join(base_dir, "DataRoot.cfg")  # nome del file .cfg

    # Parser per file di configurazione
    config = configparser.ConfigParser()
    config.read(cfg_path, encoding="utf-8")

    # Recupera il valore DataRoot
    data_root = config["DataRoot"]["DataRoot"]

    return data_root



def leggi_Config():
    dataroot = leggi_DataRoot()
    config = configparser.ConfigParser()
    config.read(dataroot, encoding="utf-8")

    if "General" not in config:
        raise ValueError("Sezione [General] non trovata nel file di configurazione")

    api_key = config["General"].get("API_KEY")
    token = config["General"].get("TOKEN")
    board_id = config["General"].get("BOARD_ID")

    return api_key, token, board_id

API_KEY, TOKEN, BOARD_ID = leggi_Config()

# Costruisco il riferimento all'applicazione → https://trello.com/b/clBWtLRJ/developssmart
board_url = f'https://api.trello.com/1/boards/{BOARD_ID}/'
card_url = 'https://api.trello.com/1/cards/'

# Costruisco la tabella con le credenziali di accesso
params = {'key': API_KEY,'token': TOKEN}

# Nome dell'etichetta su cui eseguire il filtro tra le schede
LABEL_NAME = 'BUG'

# -----------------------------------------------------------------------------------------------------------
# Metodi per fare rischieste all'API trello
# -----------------------------------------------------------------------------------------------------------

# Ottiene l'elenco delle bacheche
response = requests.get("https://api.trello.com/1/members/me/boards", params=params)
boards = response.json()

# Ottiene i dati della board corrente
response = requests.get(board_url, params=params)
board_data = response.json()

# Ottieni tutte le liste della bacheca
lists_url = board_url + 'lists'
lists_response = requests.get(lists_url, params=params)
lists = lists_response.json()

# Ottieni tutte le schede della bacheca
cards_url = board_url + 'cards'
cards_response = requests.get(cards_url, params=params)
cards = cards_response.json()

# Ottieni tutte le etichette della bacheca
labels_url = board_url + 'labels'
labels_response = requests.get(labels_url, params=params)
labels = labels_response.json()

# -----------------------------------------------------------------------------------------------------------
# Metodi per cercare 
# -----------------------------------------------------------------------------------------------------------
def GetListByName(list_name):
    for lst in lists:
        print(lst['name'].lower)
        if lst['name'].lower() == list_name.lower():
            return lst

def GetLabelIdByName(label_name):
    # Trova l'ID dell'etichetta label_name
    label_id = None
    for label in labels:
        if label['name'].lower() == label_name.lower():
            return label['id']
    # Se non esiste l'ID allora esco dal programma
    if not label_id:
        print(f"Etichetta '{label_name}' non trovata.")
        return None

def GetCardListByLabelName(label_name, list_card = None):
    # se non è assegnata una lista di cards nei parametri allorca cerco su tutte le cards
    if not list_card:
        list_card = cards

    # Trova l'ID dell'etichetta label_name
    label_id = GetLabelIdByName(label_name)
    if not label_id:
        return None

    # Ottengo la tabella delle card che contengono l'etichetta BUG
    label_cards = []
    for card in list_card:
        for label in card['labels']:
            if label['id'] == label_id:
                label_cards.append(card)
                # Esco dal ciclo interno appena trova l'etichetta corrispondente
                break  

    # Stampo i titoli delle schede che hanno l'etichetta indicata in ricerca
    print(f"\nSchede con etichetta '{label_name}':\n")
    for card in label_cards:
        print(f"- {card['name']}")

    # restituisco la teballe delle cards con la label specificata
    return label_cards

def GetLabelInCard(card_id):
    label_cards = []
    for card in cards:
        if card['id'] == card_id:
            for label in card['labels']:
                label_cards.append(label)
            return label_cards

def CalcolaDifferenzaDate(due_date_str):
    if not due_date_str:
        return
    due_date = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M:%S.000Z')
    due_date = due_date.replace(tzinfo=timezone.utc)  
    # Ottiene la data e ora attuale in UTC
    now = datetime.now(timezone.utc)
    # Calcolo la differenza
    return due_date - now

# Stampa tutte le board con nome e ID
for board in boards:
    print(f"📋 {board['name']} (ID: {board['id']})")

# Scorri ogni elemento nella lista della bacheca e stampala
print("📋 Nome della bacheca corrente:", board_data['name'])
for lst in lists:
    # Controlla se il nome della lista è 'Bugs'
    print(lst['name'])

# recupero le liste delle cards con le etichette indicate
machine_cards = GetCardListByLabelName('MACH')
bug_cards = GetCardListByLabelName('BUG')

ALTA_bug_card = GetCardListByLabelName('ALTA', bug_cards)

# -----------------------------------------------------------------------------------------------------------
# Per ogni scheda MACHINE stampo l'elenco delle BUGS associate e lo stato
# 🕰️: indica la data di scadenza
# ⏳: indica il tempo rimanente alla scadenza
# 🏷️: etichetta
# -----------------------------------------------------------------------------------------------------------
def Print_BugCard():
    # Stampo per ogni Card il suo elenco
    for card in bug_cards:
        card_id = card['id']
        card_name = card['name']
        card_due_date = card['due']
        card_labels = GetLabelInCard(card_id)
        print(f"\n📌 Card: {card_name}")
        if card_due_date:
            print(f"    🕰️  Due date: {card_due_date}")
            delta = CalcolaDifferenzaDate(card_due_date)
            if delta:
                print(f"    ⏳ Mancano {delta.days} giorni e {delta.seconds // 3600} ore")
        for label in card_labels:
            print(f"    🏷️  {label['name']}")


# -----------------------------------------------------------------------------------------------------------
# Per ogni scheda MACHINE stampo l'elenco delle BUGS associate e lo stato
# 🟢: riferimento alla scheda BUG inserita nella scheda MACHINE e risolta
# 🟡: riferimento alla scheda BUG inserita nella scheda MACHINE e NON risolta
# 🔴: riferimento alla scheda BUG NON inserita nella scheda MACHINE
# -----------------------------------------------------------------------------------------------------------
def Print_MachineCard():
    # Stampo per ogni Card il suo elenco
    for card in machine_cards:
        card_id = card['id']
        card_name = card['name']

        # Endpoint per ottenere le checklist della card
        checklist_url = card_url + card_id + '/checklists'
        checklist_response = requests.get(checklist_url, params=params)
        checklists = checklist_response.json()

        print(f"\n📌 Card: {card_name}")

        if not checklists:
            print("  Nessuna checklist trovata.")
            continue

        for checklist in checklists:
            cards_checklist = []
            print(f"  ✅ Checklist: {checklist['name']}")
            for item in checklist.get('checkItems', []):
                status = "🟢" 
                if item['state'] != 'complete' :
                    status = "🟡"
                cards_checklist.append({'name':item['name'],'status':status})

            for card in bug_cards:
                status = "🔴"
                for checks in cards_checklist:            
                    if checks['name'] == card['shortUrl'] :                   
                        status = checks['status']
                print(f"   {status} {card['name']}")


# -----------------------------------------------------------------------------------------------------------
# Inserimento di una scheda di tipo BUG nella 
# -----------------------------------------------------------------------------------------------------------
def Inserisci(_tit, _des, _labLs, _labPr):
    url_card = "https://api.trello.com/1/cards"
    bug_lst = GetListByName(_labLs)
    label_ids = []
    label_ids.append(GetLabelIdByName('BUG'))
    label_ids.append(GetLabelIdByName(_labPr))
    card_data = {
        'name': _tit,
        'desc': _des,
        'idList': bug_lst['id'],
        'idLabels': ','.join(label_ids),
        'key': API_KEY,
        'token': TOKEN
    }
    response = requests.post(url_card, data=card_data)
    return response.ok