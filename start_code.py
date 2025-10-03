# import modulen
from pathlib import Path
import json
import pprint
from database_wrapper import Database

seniority_levels = ["stagiair", "junior", "medior", "senior"]


# initialisatie

# parameters voor connectie met de database
db = Database(host="localhost", gebruiker="user", wachtwoord="password", database="attractiepark")


# main

# Haal de eigenschappen op van een personeelslid
# altijd verbinding openen om query's uit te voeren
db.connect()

# pas deze query aan om het juiste personeelslid te selecteren
select_query = "SELECT * FROM personeelslid WHERE id = 2"
personeelslid = db.execute_query(select_query)

# Zet de fysieke belasting standard op het verlaagde niveau.
max_fysieke_belasting = personeelslid[0]['verlaagde_fysieke_belasting']

# Als er geen verlaagde fysieke belasting is, bepaal deze op basis van leeftijd.
if not max_fysieke_belasting:
    if personeelslid[0]['leeftijd'] < 15:
        exit("Personeelslid is te jong.")
    if personeelslid[0]['leeftijd'] <= 24:
        max_fysieke_belasting = 10
    elif personeelslid[0]['leeftijd'] <= 40:
        max_fysieke_belasting = 30
    elif personeelslid[0]['leeftijd'] >= 51:
        max_fysieke_belasting = 20
    elif personeelslid[0]['leeftijd'] >= 150:
        exit("Leeftijd is onrealistisch hoog.")


# altijd verbinding sluiten met de database als je klaar bent
db.close()

# pprint.pp(len(onderhoudstaken))
# pprint.pp(onderhoudstaken) 
#pprint.pp(personeelslid) # print de resultaten van de query op een overzichtelijke manier
# print(personeelslid[0]['naam'])



# Haal alle onderhoudstaken op
# altijd verbinding openen om query's uit te voeren
db.connect()

# Bepaal de bevoegdheid levels die het personeelslid heeft
bevoegdheid_level = None
if personeelslid[0]['bevoegdheid'].lower() in seniority_levels:
    bevoegdheid_level = seniority_levels.index(personeelslid[0]['bevoegdheid'].lower()) + 1

    

select_query_two = f"SELECT * FROM onderhoudstaak WHERE beroepstype = '{personeelslid[0]['beroepstype']}' AND fysieke_belasting <= {max_fysieke_belasting} AND ("

# Zorg dat alle bevoegdheidsniveaus tot en met het niveau van het personeelslid worden meegenomen
for level in range(bevoegdheid_level):
    print(level);
    select_query_two += f"LOWER(bevoegdheid) = LOWER('{seniority_levels[level]}')"
    if level < bevoegdheid_level - 1:
        select_query_two += " OR "

select_query_two += ");"

onderhoudstaken = db.execute_query(select_query_two)

pprint.pp(onderhoudstaken)

# altijd verbinding sluiten met de database als je klaar bent
db.close()

#pprint.pp(onderhoudstaken) # print de resultaten van de query op een overzichtelijke manier



# verzamel alle benodigde gegevens in een dictionary
dagtakenlijst = {
    "personeelsgegevens" : {
        "naam": personeelslid[0]['naam'],
        "werktijd": personeelslid[0]['werktijd'],
        "beroepstype": personeelslid[0]['beroepstype'],
        "bevoegdheid": personeelslid[0]['bevoegdheid'],
        "specialist_in_attracties": personeelslid[0]['specialist_in_attracties'].split(','),
        "pauze_opsplitsen": bool(personeelslid[0]['pauze_opsplitsen']),
        "leeftijd": personeelslid[0]['leeftijd'],
        "verlaagde_fysieke_belasting": personeelslid[0]['verlaagde_fysieke_belasting']

    },
    "weergegevens" : {
        # STAP 4: vul aan met weergegevens
    }, 
    "dagtaken": [
        onderhoudstaken
    ],
    "totale_duur": 0 # STAP 3: aanpassen naar daadwerkelijke totale duur
}

# uiteindelijk schrijven we de dictionary weg naar een JSON-bestand, die kan worden ingelezen door de acceptatieomgeving
with open('dagtakenlijst_personeelslid_x.json', 'w') as json_bestand_uitvoer:
    json.dump(dagtakenlijst, json_bestand_uitvoer, indent=4)