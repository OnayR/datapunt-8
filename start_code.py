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

    

select_query_two = "SELECT * FROM onderhoudstaak WHERE beroepstype = %s AND fysieke_belasting <= %s AND ("

# Bouw de WHERE-voorwaarden dynamisch met placeholders
conditions = []
params = [personeelslid[0]['beroepstype'], max_fysieke_belasting]

for level in range(bevoegdheid_level):
    conditions.append("LOWER(bevoegdheid) = LOWER(%s)")
    params.append(seniority_levels[level])

# Voeg de OR-voorwaarden samen
select_query_two += " OR ".join(conditions) + ") ORDER BY bevoegdheid, prioriteit;"

# Voer de query uit met parameters
onderhoudstaken = db.execute_query(select_query_two, params)

# altijd verbinding sluiten met de database als je klaar bent
db.close()

#pprint.pp(onderhoudstaken) # print de resultaten van de query op een overzichtelijke manier

totale_duur = 0
takenlijst = []
for taak in onderhoudstaken:
    if totale_duur + taak['duur'] > personeelslid[0]['werktijd']:
        continue
    totale_duur += taak['duur']
    takenlijst.append(taak)
    pprint.pp(f"Toegevoegd: {taak} (duur: {taak['duur']} min), totale duur nu {totale_duur} min")



# verzamel alle benodigde gegevens in een dictionary
dagtakenlijst = {
    "personeelsgegevens" : {
        "naam": personeelslid[0]['naam'],
        "werktijd": personeelslid[0]['werktijd'],
        "beroepstype": personeelslid[0]['beroepstype'],
        "bevoegdheid": personeelslid[0]['bevoegdheid'],
        "specialist_in_attracties": personeelslid[0]['specialist_in_attracties'].split(',') if personeelslid[0]['specialist_in_attracties'] else [],
        "pauze_opsplitsen": bool(personeelslid[0]['pauze_opsplitsen']),
        "leeftijd": personeelslid[0]['leeftijd'],
        "max_fysieke_belasting": max_fysieke_belasting

    },
    "weergegevens" : {
        # STAP 4: vul aan met weergegevens
    }, 
    "dagtaken": [
        takenlijst
    ],
    "totale_duur": totale_duur
}

# uiteindelijk schrijven we de dictionary weg naar een JSON-bestand, die kan worden ingelezen door de acceptatieomgeving
with open('dagtakenlijst_personeelslid_x.json', 'w') as json_bestand_uitvoer:
    json.dump(dagtakenlijst, json_bestand_uitvoer, indent=4)