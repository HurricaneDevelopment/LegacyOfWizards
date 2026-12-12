#!/usr/bin/env python3
"""Legacy of Wizards – prototípus (Python + tkinter).
Indítás:  python3 legacy.py
Mentés:   mentesek/mentes.json (automatikus) + Mentés fájlba / Betöltés
A játék 1991 szeptemberében indul – egy évfolyamon vagy Harry Potterrel.
"""
import json
import math
import time
import os
import random
import copy
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

MAPPA = os.path.dirname(os.path.abspath(__file__))
MENTES_MAPPA = os.path.join(MAPPA, "mentesek")
AUTO_MENTES = os.path.join(MENTES_MAPPA, "mentes.json")

# ---------- SZÍNEK, BETŰK ----------
EJ = "#1b1530"        # éjszakai háttér
PAPIR = "#e9d8a6"     # megfakult könyvlap
PAPIR2 = "#dcc48f"
TINTA = "#3b2a17"
TINTA2 = "#6b5233"
ARANY = "#b8892b"
VOROS = "#7a1f1f"
ZOLD = "#6f8f4e"
ZOLD2 = "#2f6b2a"

CIM = ("Z003", 40)                 # kézírásos cím
FEJ = ("URW Bookman", 15, "bold")
FEJ2 = ("URW Bookman", 12, "bold")
SZOV = ("P052", 13)
SZOV_D = ("P052", 13, "italic")
KIS = ("P052", 11)
KIS_D = ("P052", 10, "italic")
NEV = ("Z003", 26)

# ---------- ALAPADATOK ----------
HAZAK = {
    "Griffendél": "#8b1e1e", "Mardekár": "#1e5b32",
    "Hollóhát": "#1f3b73", "Hugrabug": "#b8892b",
}
HONAP = ["január", "február", "március", "április", "május", "június", "július",
         "augusztus", "szeptember", "október", "november", "december"]
NEV_CSIK = {"egeszseg": "Egészség", "boldog": "Boldogság", "okos": "Okosság",
            "varazs": "Varázserő", "hirnev": "Hírnév"}
AKCIO_KOR = 2          # ennyi akciód van 2 hetente
SZOBA_HELY = 8         # ennyi hely van a szobarészedben
KULON_ORA = 50         # ennyi kapcsolatpont kell a külön órához

NEMZETEK = {   # nemzetiség: (anyanyelv/nyelvtudás, kezdő bónusz, leírás)
    "Brit": ({}, {"hirnev": 3}, "Hazai pálya: +3 Hírnév"),
    "Kanadai": ({"Francia": 40}, {"egeszseg": 3}, "Kicsit tudsz franciául, +3 Egészség"),
    "Amerikai": ({"Spanyol": 20}, {"boldog": 3}, "Kicsit tudsz spanyolul, +3 Boldogság"),
    "Német": ({"Német": 100}, {"okos": 3}, "Anyanyelv: német"),
    "Francia": ({"Francia": 100}, {"boldog": 2}, "Anyanyelv: francia"),
    "Olasz": ({"Olasz": 100}, {"boldog": 2}, "Anyanyelv: olasz"),
    "Spanyol": ({"Spanyol": 100}, {"egeszseg": 2}, "Anyanyelv: spanyol"),
    "Skandináv": ({}, {"egeszseg": 5}, "Bírod a hideget: +5 Egészség"),
    "Magyar": ({"Magyar": 100}, {"okos": 2}, "Anyanyelv: magyar"),
    "Orosz": ({}, {"varazs": 5}, "Durmstrang közelében nőttél fel: +5 Varázserő"),
}
NYELVEK = ["Német", "Francia", "Olasz", "Spanyol", "Kínai", "Latin", "Magyar"]

VARAZSLATOK = [   # "ev": ettől az évfolyamtól tanulható
    {"id": "lebeg", "ev": 1, "nev": "Lebegtetés", "kat": "Mindennapi", "ar": 2, "leiras": "Wingardium Leviosa! Tárgyak lebegnek."},
    {"id": "feny", "ev": 1, "nev": "Fénybűbáj", "kat": "Mindennapi", "ar": 2, "leiras": "Lumos! Fény gyúl a pálcád hegyén."},
    {"id": "javit", "ev": 1, "nev": "Javítóbűbáj", "kat": "Mindennapi", "ar": 3, "leiras": "Reparo! Megjavítja a törött dolgokat."},
    {"id": "lefegy", "ev": 1, "nev": "Lefegyverzés", "kat": "Párbaj", "ar": 3, "leiras": "Expelliarmus! Kiüti a pálcát."},
    {"id": "atvalt", "ev": 1, "nev": "Átváltoztatás I.", "kat": "Óra", "ar": 4, "leiras": "Gyufából tű – jobb jegy."},
    {"id": "bajital", "ev": 1, "nev": "Bájitalfőzés I.", "kat": "Óra", "ar": 4, "leiras": "Egyszerű bájitalok – jobb jegy."},
    {"id": "alohom", "ev": 2, "nev": "Ajtónyitó bűbáj", "kat": "Mindennapi", "ar": 3, "leiras": "Alohomora! Kinyitja a zárakat."},
    {"id": "csikl", "ev": 2, "nev": "Csiklandozó bűbáj", "kat": "Párbaj", "ar": 3, "leiras": "Rictusempra! Az ellenfél nevetőgörcsöt kap."},
    {"id": "pajzs", "ev": 2, "nev": "Pajzsbűbáj", "kat": "Védekezés", "ar": 4, "leiras": "Protego! Visszaveri a gyenge átkokat."},
    {"id": "atvalt2", "ev": 2, "nev": "Átváltoztatás II.", "kat": "Óra", "ar": 5, "leiras": "Bogárból gomb – még jobb jegy."},
    {"id": "riddik", "ev": 3, "nev": "Mumus-űző bűbáj", "kat": "Védekezés", "ar": 4, "leiras": "Riddikulusz! Nevetségessé teszi a mumust."},
    {"id": "patron", "ev": 3, "nev": "Patrónus", "kat": "Védekezés", "ar": 12, "leiras": "Expecto Patronum! Ezüst őrző-állat."},
    {"id": "bajital2", "ev": 3, "nev": "Bájitalfőzés II.", "kat": "Óra", "ar": 5, "leiras": "Zsugorító főzet és társai."},
    {"id": "invito", "ev": 4, "nev": "Invito bűbáj", "kat": "Mindennapi", "ar": 5, "leiras": "Accio! Magadhoz hívod a tárgyakat."},
    {"id": "akadaly", "ev": 4, "nev": "Akadályozó ártás", "kat": "Párbaj", "ar": 5, "leiras": "Impedimenta! Lelassítja az ellenfelet."},
    {"id": "robbant", "ev": 4, "nev": "Robbantó átok", "kat": "Párbaj", "ar": 6, "leiras": "Reducto! Szétzúzza az akadályokat."},
    {"id": "kabit", "ev": 5, "nev": "Kábítás", "kat": "Párbaj", "ar": 5, "leiras": "Stupor! Elkábítja az ellenfelet."},
    {"id": "eltunt", "ev": 5, "nev": "Eltüntető bűbáj", "kat": "Óra", "ar": 6, "leiras": "Evanesco! Eltünteti a tárgyakat."},
    {"id": "nema", "ev": 6, "nev": "Néma varázslás", "kat": "Párbaj", "ar": 8, "leiras": "Varázslás kimondott szó nélkül."},
    {"id": "gyogy", "ev": 6, "nev": "Gyógyító bűbáj", "kat": "Védekezés", "ar": 5, "leiras": "Episkey! Begyógyítja a kisebb sebeket."},
    {"id": "hoppanal", "ev": 6, "nev": "Hoppanálás", "kat": "Mindennapi", "ar": 10, "leiras": "Eltűnsz és máshol bukkansz fel."},
    {"id": "protmax", "ev": 7, "nev": "Nagy pajzsbűbáj", "kat": "Védekezés", "ar": 10, "leiras": "Protego Maxima! Az egész kastélyt védi."},
    {"id": "fidelius", "ev": 7, "nev": "Fidelius-bűbáj", "kat": "Védekezés", "ar": 12, "leiras": "Egy titkot egy ember szívébe zár."},
    {"id": "atvalt3", "ev": 7, "nev": "Átváltoztatás mestere", "kat": "Óra", "ar": 10, "leiras": "Bármit bármivé – RAVASZ-szint."},
]
VARAZS_NEV = {v["id"]: v["nev"] for v in VARAZSLATOK}

# ---------- PÉNZ ----------
TANSZEREK = [("Talár (3 db)", 4), ("Tankönyvek", 6), ("Bájital-hozzávalók", 3), ("Pergamen, tinta, pennák", 1)]
TANSZER_AR = sum(a for _, a in TANSZEREK)
OSZTONDIJ_EV = 3       # a mugli-ivadékok tanszereit eddig az évig a Roxfort fizeti

# Abszol út – kisebb tárgyak (hely: a szobarészedben; fogy: azonnal elfogy, nem foglal helyet)
BOLT = [
    {"id": "csoki", "nev": "Csokibéka-doboz", "ar": 1, "hely": 0, "fogy": True, "hatas": {"boldog": 5}, "leiras": "Kártyával! Talán Dumbledore lesz benne."},
    {"id": "drazse", "nev": "Bertie Botts Drazsé", "ar": 1, "hely": 0, "fogy": True, "hatas": {"boldog": 4}, "leiras": "Mindenízű. Tényleg MINDEN ízű."},
    {"id": "pergamen", "nev": "Extra pergamencsomag", "ar": 1, "hely": 0, "fogy": True, "hatas": {"okos": 3}, "leiras": "Több jegyzet, jobb jegyek."},
    {"id": "emlek", "nev": "Emlékeztető gömb", "ar": 3, "hely": 1, "hatas": {"okos": 3}, "leiras": "Pirosan világít, ha elfelejtettél valamit."},
    {"id": "sakk", "nev": "Varázslósakk-készlet", "ar": 4, "hely": 2, "hatas": {"okos": 4, "boldog": 3}, "leiras": "A bábuk maguk lépnek – és vitatkoznak."},
    {"id": "kopko", "nev": "Köpkő-készlet", "ar": 2, "hely": 1, "hatas": {"boldog": 3}, "leiras": "Ha veszítesz, büdös lé fröccsen rád."},
    {"id": "palcatisztito", "nev": "Pálcaápoló készlet", "ar": 2, "hely": 1, "hatas": {"varazs": 3}, "leiras": "Csillogó pálca, pontosabb varázslatok."},
    {"id": "kesztyu", "nev": "Sárkánybőr kesztyű", "ar": 3, "hely": 1, "hatas": {"egeszseg": 3}, "leiras": "Gyógynövénytanra kötelező… majdnem."},
    {"id": "tavcso", "nev": "Rézből készült távcső", "ar": 5, "hely": 2, "hatas": {"okos": 4}, "leiras": "Csillagászathoz kiváló."},
    {"id": "lampas", "nev": "Bűvös lámpás", "ar": 2, "hely": 1, "hatas": {"boldog": 2}, "kor": {"boldog": 0}, "leiras": "Meleg fény a hideg pincében."},
    {"id": "poszter", "nev": "Kviddics-poszter", "ar": 1, "hely": 1, "hatas": {"boldog": 2, "kv": 1}, "leiras": "A játékosok integetnek rajta."},
    {"id": "kviddicskonyv", "nev": "Kviddics a javából (könyv)", "ar": 2, "hely": 1, "hatas": {"kv": 5, "okos": 1}, "leiras": "Minden szabály és trükk."},
    {"id": "varangy", "nev": "Varangy", "ar": 3, "hely": 1, "hatas": {"boldog": 3}, "kor": {"boldog": 1}, "leiras": "Háziállat. Néha megszökik."},
    {"id": "macska", "nev": "Macska", "ar": 8, "hely": 2, "hatas": {"boldog": 3}, "kor": {"boldog": 3}, "leiras": "Háziállat. Dorombol, ha szomorú vagy."},
    {"id": "bagoly", "nev": "Bagoly (Eeylops)", "ar": 10, "hely": 2, "hatas": {"boldog": 2}, "kor": {"boldog": 2, "kapcs": 2}, "leiras": "Háziállat. Leveleket visz a barátaidnak."},
    {"id": "fonix", "nev": "Főnix", "ar": 40, "hely": 3, "hatas": {"boldog": 5, "hirnev": 5}, "kor": {"boldog": 2, "kapcs": 3, "g": 1}, "leiras": "Ritka és csodás! Hamvaiból újjászületik."},
    {"id": "comet", "nev": "Comet 260 seprű", "ar": 15, "hely": 3, "min_ev": 2, "hatas": {"kv": 12}, "leiras": "Megbízható seprű. 2. évtől."},
    {"id": "nimbus", "nev": "Nimbus 2000 seprű", "ar": 30, "hely": 3, "min_ev": 2, "hatas": {"kv": 22, "hirnev": 5}, "leiras": "A leggyorsabb seprű! 2. évtől."},
]
BOLT_ID = {t["id"]: t for t in BOLT}
ALLATOK = {"macska", "bagoly", "varangy", "fonix"}   # háziállatokat nem lehet kidobni

MUNKAK = [   # (id, név, hatás, feltétel)
    ("bagoly", "Bagolyház takarítása", {"g": 1, "boldog": -2, "egeszseg": -1}, {}),
    ("hagrid", "Segítek Hagridnak a vadőrlaknál", {"g": 1, "egeszseg": 2, "boldog": 1}, {}),
    ("korrep", "Korrepetálás kisebbeknek", {"g": 2, "okos": 1}, {"okos": 45}),
    ("bajital", "Bájital-árusítás titokban (kockázatos!)", {"g": 4}, {"varazslat": "bajital"}),
    ("seprus", "Kisegítés a Három Seprűben (Roxmorts)", {"g": 3, "egeszseg": -1}, {"ev": 3}),
]

# ---------- KAPCSOLATOK ----------
DIAKOK = {   # név: (ház, melyik évtől van a Roxfortban)
    "Harry Potter": ("Griffendél", 1), "Ron Weasley": ("Griffendél", 1), "Hermione Granger": ("Griffendél", 1),
    "Neville Longbottom": ("Griffendél", 1), "Seamus Finnigan": ("Griffendél", 1), "Dean Thomas": ("Griffendél", 1),
    "Fred Weasley": ("Griffendél", 1), "George Weasley": ("Griffendél", 1), "Ginny Weasley": ("Griffendél", 2),
    "Draco Malfoy": ("Mardekár", 1), "Pansy Parkinson": ("Mardekár", 1), "Blaise Zabini": ("Mardekár", 1),
    "Crak": ("Mardekár", 1), "Monstro": ("Mardekár", 1), "Theodore Nott": ("Mardekár", 1),
    "Padma Patil": ("Hollóhát", 1), "Terry Boot": ("Hollóhát", 1), "Michael Corner": ("Hollóhát", 1),
    "Cho Chang": ("Hollóhát", 1), "Luna Lovegood": ("Hollóhát", 2),
    "Hannah Abbott": ("Hugrabug", 1), "Ernie Macmillan": ("Hugrabug", 1), "Susan Bones": ("Hugrabug", 1),
    "Justin Finch-Fletchley": ("Hugrabug", 1), "Cedric Diggory": ("Hugrabug", 1),
}
KEZDO_DIAK = {
    "Griffendél": {"Neville Longbottom": 20, "Seamus Finnigan": 15, "Hermione Granger": 5, "Ron Weasley": 5, "Draco Malfoy": -25},
    "Mardekár": {"Blaise Zabini": 20, "Pansy Parkinson": 15, "Draco Malfoy": 10, "Harry Potter": -30,
                 "Ron Weasley": -25, "Hermione Granger": -20},
    "Hollóhát": {"Terry Boot": 20, "Padma Patil": 15, "Cho Chang": 5, "Draco Malfoy": -25},
    "Hugrabug": {"Hannah Abbott": 20, "Ernie Macmillan": 15, "Cedric Diggory": 5, "Draco Malfoy": -25},
}
HARRY_TRIO = {"Harry Potter", "Ron Weasley", "Hermione Granger"}
# Mardekárosoknak más válaszok a Harry-s eseményeknél
MARDEKAR_V = {
    "harry": [("Gúnyosan nézek rá", {"@Harry Potter": -5, "@Draco Malfoy": 5, "hirnev": 2}),
              ("Megjegyzem magamnak: ő az ellenség", {"okos": 2, "@Harry Potter": -3})],
    "elsomeccs": [("Remélem, leesik a seprűről!", {"boldog": 3, "@Draco Malfoy": 3}),
                  ("Figyelem, hogyan repül – tanulok belőle", {"kv": 3, "okos": 1})],
    "hazkupa1": [("Ez csalás! Mi nyertünk volna!", {"hirnev": 2, "boldog": -3, "@Harry Potter": -5}),
                 ("Jövőre bosszút állunk", {"varazs": 2, "boldog": -1})],
    "visszatert": [("Potter csak figyelmet akar", {"@Harry Potter": -5, "@Draco Malfoy": 3}),
                   ("Csendben figyelek – mi lesz most?", {"okos": 3, "varazs": 1})],
    "ds": [("Feljelentem őket Umbridge-nál", {"#Dolores Umbridge": 10, "@Harry Potter": -10, "hirnev": 3}),
           ("Titokban kémkedek utánuk", {"okos": 3, "varazs": 3}),
           ("Nem foglalkozom velük", {"boldog": 1})],
}
HAZVEZETO = {"Griffendél": "Minerva McGalagony", "Mardekár": "Perselus Piton",
             "Hollóhát": "Filius Flitwick", "Hugrabug": "Pomona Bimba"}
TANAR_TARGY = {
    "Albus Dumbledore": "igazgató", "Minerva McGalagony": "Átváltoztatástan", "Perselus Piton": "Bájitaltan",
    "Filius Flitwick": "Bűbájtan", "Pomona Bimba": "Gyógynövénytan", "Madam Hooch": "Repülés",
    "Quirinus Mógus": "Sötét varázslatok kivédése", "Gilderoy Lockhart": "Sötét varázslatok kivédése",
    "Remus Lupin": "Sötét varázslatok kivédése", "Alastor Mordon": "Sötét varázslatok kivédése",
    "Dolores Umbridge": "Sötét varázslatok kivédése", "Horatius Lumpsluck": "Bájitaltan",
    "Amycus Carrow": "Sötét varázslatok kivédése",
}
SVK_TANAR = {1: "Quirinus Mógus", 2: "Gilderoy Lockhart", 3: "Remus Lupin", 4: "Alastor Mordon",
             5: "Dolores Umbridge", 6: "Perselus Piton", 7: "Amycus Carrow"}
GONOSZ = {"Dolores Umbridge", "Amycus Carrow"}
KULON_HATAS = {
    "igazgató": {"varazs": 4, "okos": 4, "vp": 2}, "Átváltoztatástan": {"okos": 3, "varazs": 3, "vp": 1},
    "Bájitaltan": {"okos": 5, "vp": 1}, "Bűbájtan": {"varazs": 5, "vp": 1},
    "Gyógynövénytan": {"egeszseg": 3, "okos": 2, "vp": 1}, "Repülés": {"kv": 6, "egeszseg": 2},
    "Sötét varázslatok kivédése": {"varazs": 4, "egeszseg": 1, "vp": 1},
}


def aktiv_tanarok(ev):
    t = ["Minerva McGalagony", "Filius Flitwick", "Pomona Bimba", "Madam Hooch", SVK_TANAR.get(ev, "Amycus Carrow")]
    t.insert(0, "Albus Dumbledore" if ev <= 6 else "Perselus Piton")
    t.append("Perselus Piton" if ev <= 5 else "Horatius Lumpsluck")
    return list(dict.fromkeys(t))


def targy(nev, ev):
    if nev == "Perselus Piton":
        return "igazgató" if ev >= 7 else ("Sötét varázslatok kivédése" if ev == 6 else "Bájitaltan")
    return TANAR_TARGY[nev]


# ---------- HÁZAK: előnyök + saját fókuszfa ----------
HAZ_INFO = {
    "Griffendél": {"masodik": "#d4a52c", "betu": "G", "fa": "Az oroszlán szíve",
                   "kezdo": {"egeszseg": 10, "hirnev": 5},
                   "elony": ["Kezdés: +10 Egészség, +5 Hírnév",
                             "Párbaj-varázslatok 2 VP-vel olcsóbbak",
                             "Később: a párbajban az első varázslatod erősebb"]},
    "Mardekár": {"masodik": "#c0c6c9", "betu": "M", "fa": "A kígyó ambíciója",
                 "kezdo": {"hirnev": 10, "vp": 5},
                 "elony": ["Kezdés: +10 Hírnév, +5 VP",
                           "Ravasz alkuk: körönként +1 extra VP",
                           "Később: a sötét út könnyebben elérhető"]},
    "Hollóhát": {"masodik": "#b08d57", "betu": "H", "fa": "A sas bölcsessége",
                 "kezdo": {"okos": 15},
                 "elony": ["Kezdés: +15 Okosság",
                           "Minden fókusz 1 körrel rövidebb",
                           "Később: jobb jegyek a vizsgákon"]},
    "Hugrabug": {"masodik": "#1c1c1c", "betu": "H", "fa": "A borz hűsége",
                 "kezdo": {"boldog": 10, "egeszseg": 5},
                 "elony": ["Kezdés: +10 Boldogság, +5 Egészség",
                           "Az események rossz hatása csak feleakkora",
                           "Hű barátok: minden kör végén +1 Boldogság"]},
}
HAZ_FAJL = {"Griffendél": "griffendel", "Mardekár": "mardekar", "Hollóhát": "hollohat", "Hugrabug": "hugrabug"}

# Minden fa ugyanolyan alakú (11 fókusz). A 7. és 8. kizárja egymást.
POZ = [(320, 15), (100, 115), (320, 115), (540, 115), (100, 215), (320, 215), (540, 215),
       (10, 325), (210, 325), (430, 325), (430, 435),
       (10, 545), (210, 545), (430, 545), (610, 435), (610, 545), (10, 655), (210, 655), (430, 655)]
ELO = [[], [0], [0], [0], [1], [2], [3], [4], [4], [5, 6], [9],
       [7], [8], [10], [9], [14], [11], [12], [13, 15]]
FA_ADAT = {
    "Griffendél": [
        ("A vörös-arany klubhelyiség", 2, {"boldog": 10}),
        ("Bátorságpróba", 3, {"egeszseg": 5, "hirnev": 5}),
        ("Párbajhős", 3, {"varazs": 10}),
        ("Seprűre fel!", 3, {"hirnev": 10, "egeszseg": 5}),
        ("A Tiltott Rengeteg széle", 4, {"varazs": 10, "okos": 5}),
        ("Párbajklub bajnoka", 4, {"varazs": 10, "vp": 3}),
        ("Házkupa-roham", 4, {"hirnev": 15}),
        ("A LOVAGOK ÚTJA", 5, {"hirnev": 15, "egeszseg": 10}),
        ("LÁZADÓ OROSZLÁN", 5, {"varazs": 20, "boldog": 5, "hirnev": -5}),
        ("A diákok védelmezője", 5, {"hirnev": 15, "boldog": 5}),
        ("Griffendél öröksége", 6, {"vp": 10, "hirnev": 10}),
        ("A kerekasztal lovagjai", 5, {"hirnev": 10, "@Neville Longbottom": 10}),
        ("Szabályszegők klubja", 5, {"varazs": 10, "boldog": 10}),
        ("Kardforgató varázsló", 6, {"varazs": 15, "egeszseg": 5}),
        ("Az oroszlán ordítása", 5, {"hirnev": 10, "varazs": 5}),
        ("Kviddicskapitány", 6, {"kv": 20, "hirnev": 10}),
        ("Griffendél kardja", 7, {"varazs": 20, "hirnev": 15}),
        ("A Főnix Rendjének barátja", 7, {"varazs": 15, "#Albus Dumbledore": 20}),
        ("A ROXFORT HŐSE", 8, {"hirnev": 30, "boldog": 15, "varazs": 15})],
    "Mardekár": [
        ("A tó alatti klubhelyiség", 2, {"boldog": 5, "hirnev": 5}),
        ("Ravasz alkuk", 3, {"vp": 4, "g": 3}),
        ("Régi családok barátsága", 3, {"hirnev": 10}),
        ("Bájitalmester tanítványa", 3, {"okos": 10}),
        ("Titkos adósságkönyv", 4, {"vp": 6, "hirnev": 5, "g": 5}),
        ("Prefektusi jelvény", 4, {"hirnev": 15}),
        ("Ősi bájitalok", 4, {"varazs": 10, "okos": 5}),
        ("A SÖTÉT HATALOM", 5, {"varazs": 25, "boldog": -10}),
        ("AZ ÚJ MARDEKÁR", 5, {"hirnev": 15, "boldog": 10}),
        ("Kígyók hálózata", 5, {"hirnev": 10, "vp": 5}),
        ("Mardekár öröksége", 6, {"vp": 10, "varazs": 10}),
        ("Sötét tudás könyvtára", 5, {"varazs": 15, "okos": 5}),
        ("Barátok mindenhol", 5, {"hirnev": 10, "boldog": 10}),
        ("A Kamra titka", 6, {"varazs": 20, "boldog": -5}),
        ("Piton kedvence", 5, {"okos": 10, "#Perselus Piton": 15}),
        ("A Minisztérium kapui", 6, {"hirnev": 15, "g": 10}),
        ("Mardekár medálja", 7, {"varazs": 20, "vp": 5}),
        ("Tisztességes kígyó", 7, {"hirnev": 15, "boldog": 15}),
        ("A KÍGYÓK KIRÁLYA", 8, {"hirnev": 25, "varazs": 20, "g": 15})],
    "Hollóhát": [
        ("A torony csillagai", 2, {"okos": 10}),
        ("A könyvtár ura", 3, {"okos": 15}),
        ("A rejtvényajtó mestere", 3, {"okos": 5, "boldog": 5}),
        ("Csillagászati éjszakák", 3, {"varazs": 5, "okos": 5}),
        ("A tiltott részleg", 4, {"varazs": 15, "vp": 5}),
        ("Saját varázslat feltalálása", 4, {"varazs": 10, "vp": 4}),
        ("Az elveszett diadém nyoma", 4, {"okos": 10, "hirnev": 5}),
        ("TUDÁS BÁRMI ÁRON", 5, {"varazs": 20, "okos": 10, "egeszseg": -10}),
        ("A TUDÁS MINDENKIÉ", 5, {"hirnev": 15, "boldog": 10}),
        ("Hollóhát-kutatócsoport", 5, {"okos": 10, "hirnev": 10}),
        ("Hollóhát öröksége", 6, {"vp": 10, "okos": 10}),
        ("Tiltott kísérletek", 5, {"varazs": 15, "egeszseg": -5}),
        ("Nyitott könyvtár", 5, {"okos": 10, "hirnev": 10}),
        ("Az idő titkai", 6, {"okos": 15, "varazs": 10}),
        ("Nyelvek mestere", 5, {"okos": 10, "hirnev": 5}),
        ("Saját bájital-recept", 6, {"okos": 10, "g": 8}),
        ("Az elveszett diadém", 7, {"okos": 20, "varazs": 10}),
        ("Hollóhát tanítványai", 7, {"hirnev": 20, "boldog": 10}),
        ("A LEGBÖLCSEBB VARÁZSLÓ", 8, {"okos": 30, "varazs": 15, "hirnev": 15})],
    "Hugrabug": [
        ("A konyha melletti klubhelyiség", 2, {"boldog": 10, "egeszseg": 5}),
        ("Barátok mindenkivel", 3, {"boldog": 10, "hirnev": 5}),
        ("Gyógynövénykert", 3, {"okos": 5, "egeszseg": 10}),
        ("Szorgalmas munka", 3, {"okos": 10, "g": 2}),
        ("A házimanók barátja", 4, {"boldog": 10, "vp": 3}),
        ("Gyógyító varázslatok", 4, {"egeszseg": 15, "varazs": 5}),
        ("Csendes hős", 4, {"hirnev": 10, "varazs": 5}),
        ("A BÉKE HÁZA", 5, {"boldog": 15, "hirnev": 10}),
        ("A BORZ NEM HÁTRÁL", 5, {"varazs": 15, "egeszseg": 10}),
        ("A házak egyesítése", 5, {"hirnev": 20}),
        ("Hugrabug öröksége", 6, {"vp": 10, "boldog": 10}),
        ("A béke követe", 5, {"hirnev": 10, "boldog": 10}),
        ("Harcos borz", 5, {"varazs": 10, "egeszseg": 10}),
        ("Mindenki barátja", 6, {"boldog": 15, "hirnev": 10}),
        ("Bimba professzor segédje", 5, {"okos": 10, "#Pomona Bimba": 15}),
        ("Gyógyító kezek", 6, {"egeszseg": 20, "hirnev": 5}),
        ("Hugrabug kupája", 7, {"hirnev": 20, "boldog": 10}),
        ("A gyengék védelmezője", 7, {"varazs": 15, "hirnev": 15}),
        ("A ROXFORT SZÍVE", 8, {"boldog": 25, "hirnev": 25, "egeszseg": 10})],
}
FA_EV = [1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5, 5, 5, 4, 5, 6, 6, 7]   # ettől az évtől látszik a fókusz
FOKUSZ_AR = {2: 2, 3: 3, 4: 4, 5: 6, 6: 8, 7: 10, 8: 14}   # ennyi VP kell a fókusz elindításához


def fa_keszit(lista):
    fa = []
    for i, (nev, kor, hatas) in enumerate(lista):
        h = dict(hatas)
        f = {"id": str(i), "nev": nev, "kor": kor, "x": POZ[i][0], "y": POZ[i][1],
             "elo": [str(e) for e in ELO[i]], "hatas": h, "ar": FOKUSZ_AR[kor], "ev": FA_EV[i]}
        if i in (7, 8):
            f["kizar"] = "8" if i == 7 else "7"
        fa.append(f)
    return fa


FOKUSZFAK = {haz: fa_keszit(l) for haz, l in FA_ADAT.items()}
F_SZ, F_M = 165, 70   # fókusz-doboz szélessége, magassága


# ---------- ESEMÉNYEK ----------
# Egy válasz: (szöveg, hatás) vagy (szöveg, hatás, feltétel).
# Hatás kulcsai: statok, "vp", "g" (galleon), "kv" (kviddics), "@Diák neve", "#Tanár neve".
# Feltétel: {"okos": 50}, {"varazslat": "lefegy"}, {"nyelv": ["Francia", 50]}, {"g": 2}
# ido: "tan" (tanítás), "szunet" (bármelyik szünet), "oszi", "teli", "tavaszi", "nyar"
def E(id, ido, sz, v, ev=(1, 7), haz=None):
    return {"id": id, "ido": ido, "sz": sz, "v": v, "ev": ev, "haz": haz}


ESEMENYEK = [
    # --- tanítási időszak ---
    E("talar", "tan", "Egy idősebb diák kineveti a régi, foltos talárodat.", [
        ("Visszaszólok", {"hirnev": 3, "boldog": -2}),
        ("Nem törődöm vele", {"boldog": -4}),
        ("Megbűvölöm a cipőfűzőjét", {"boldog": 5, "hirnev": -2, "vp": 1}, {"varazslat": "lebeg"})]),
    E("konyv", "tan", "A könyvtárban egy poros, név nélküli könyvet találsz.", [
        ("Elolvasom", {"okos": 5, "varazs": 2}),
        ("Leadom Madam Cvikkernek", {"hirnev": 3}),
        ("Elrejtem a párnám alá", {"varazs": 5, "boldog": -2})]),
    E("dolgozat", "tan", "Dolgozat bűbájtanból holnap!", [
        ("Egész éjjel tanulok", {"okos": 6, "egeszseg": -5}),
        ("Kicsit tanulok, aztán alszom", {"okos": 3, "#Filius Flitwick": 2}),
        ("Majd lesz valahogy", {"boldog": 3, "okos": -3, "#Filius Flitwick": -3})]),
    E("manok", "tan", "A házimanók meghívnak a konyhába egy forró csokira.", [
        ("Elfogadom!", {"boldog": 6, "egeszseg": 2}),
        ("Segítek nekik mosogatni", {"hirnev": 2, "boldog": 4, "vp": 1})]),
    E("parbajklub", "tan", "Párbajklub nyílik a Nagyteremben.", [
        ("Jelentkezem", {"varazs": 5, "egeszseg": -3, "vp": 1}),
        ("Csak nézem", {"okos": 2})], (2, 7)),
    E("csokibeka", "tan", "Valaki egy csokibékát tesz az asztalodra: „Barátok?”", [
        ("Megkeresem, ki volt", {"boldog": 6, "hirnev": 2}),
        ("Gyanús… nem eszem meg", {"okos": 2})]),
    E("zaj", "tan", "Éjjel zajt hallasz a folyosón.", [
        ("Utánanézek", {"varazs": 4, "hirnev": 2, "egeszseg": -4}),
        ("Fénybűbájjal nézek körül", {"varazs": 4, "okos": 2}, {"varazslat": "feny"}),
        ("A takaró alatt maradok", {"egeszseg": 2})]),
    E("lepcso", "tan", "A mozgó lépcső rossz irányba fordul, és elkésel az átváltoztatástan-óráról.", [
        ("Bocsánatot kérek McGalagonytól", {"#Minerva McGalagony": 2, "okos": 1}),
        ("Megsimogatom a padon ülő cirmost", {"boldog": 3, "#Minerva McGalagony": -4})]),
    E("hoborc", "tan", "Hóborc, a kopogószellem tintát borít a házi feladatodra.", [
        ("Újraírom", {"okos": 3, "boldog": -3}),
        ("Szólok a Véres Bárónak", {"hirnev": 2, "boldog": 2}),
        ("Megjavítom bűbájjal", {"varazs": 3, "boldog": 2}, {"varazslat": "javit"})]),
    E("pitonkerdes", "tan", "Bájitaltanon Piton rád szegezi a tekintetét: „Mit kapok, ha ürömgyökeret "
                            "adok az aszfodéloszgyökér-porhoz?”", [
        ("Az élő halál eszenciáját!", {"okos": 3, "#Perselus Piton": 6}, {"okos": 50}),
        ("Fogalmam sincs…", {"#Perselus Piton": -4, "boldog": -2}),
        ("Hermione tudja, kérdezze őt!", {"@Hermione Granger": 3, "#Perselus Piton": -3})], (1, 5)),
    E("repules", "tan", "Repülésóra Madam Hoochnál! A seprű ott fekszik melletted a füvön.", [
        ("FEL! – kiáltom bátran", {"kv": 5, "hirnev": 2, "#Madam Hooch": 3}),
        ("Óvatosan próbálkozom", {"kv": 2, "egeszseg": 1}),
        ("Félek a magasban…", {"boldog": -2, "okos": 2})], (1, 1)),
    E("levelek", "tan", "Bagolyposta a reggelinél: mindenki levelet kap otthonról – csak te nem.", [
        ("Elszomorodom", {"boldog": -5}),
        ("Írok magamnak egy vicces levelet", {"boldog": 3, "okos": 1}),
        ("Megkérem a barátaimat, írjunk egymásnak", {"boldog": 4, "hirnev": 1})]),
    E("unikornis", "tan", "Azt suttogják: a Tiltott Rengetegben unikornist láttak.", [
        ("Éjjel kimegyek megnézni", {"varazs": 5, "egeszseg": -5, "hirnev": 3}),
        ("Hagridot kérdezem róla", {"okos": 3, "boldog": 2}),
        ("Ostobaság, maradok", {"egeszseg": 1})]),
    E("cvikker", "tan", "Madam Cvikker rajtakap, hogy a könyvtárban eszel.", [
        ("Bocsánatot kérek", {"hirnev": -1}),
        ("Elbújok a polcok között", {"boldog": 2, "hirnev": -3})]),
    E("nick", "tan", "Félig Fej Nélküli Nick elmeséli, miért nem vették fel a Fejvesztett Vadászatra.", [
        ("Végighallgatom", {"boldog": 3, "okos": 2}),
        ("Bocsánat, rohannom kell", {"egeszseg": 1})]),
    E("hazpont", "tan", "Órán jól válaszolsz – 10 pontot kap a házad!", [
        ("Szerényen mosolygok", {"hirnev": 4}),
        ("Felállok és meghajolok", {"hirnev": 5, "boldog": 3, "okos": -1})]),
    E("frics", "tan", "Frics rajtakap, hogy takarodó után kint jársz. Büntetőmunka!", [
        ("Szorgalmasan dolgozom", {"egeszseg": -3, "hirnev": 1}),
        ("Közben felfedezem a pincét", {"varazs": 3, "okos": 2, "egeszseg": -3})]),
    E("sakk", "tan", "Valaki varázslósakkra hív a klubhelyiségben.", [
        ("Elfogadom", {"okos": 4, "boldog": 2}),
        ("Fogadjunk 1 galleonba!", {"g": 1, "okos": 2, "hirnev": 1}, {"g": 1}),
        ("Inkább csak nézem", {"boldog": 1})]),
    E("mandragora", "tan", "Gyógynövénytanon mandragórát ültettek át. Lecsúszik a fülvédőd!", [
        ("Gyorsan visszahúzom", {"egeszseg": -2, "okos": 3}),
        ("A padtársamnak is segítek", {"hirnev": 3, "#Pomona Bimba": 4, "egeszseg": -3})], (2, 7)),
    E("neville", "tan", "Neville felrobbantja az üstjét bájitaltanon!", [
        ("Segítek neki takarítani", {"@Neville Longbottom": 6, "egeszseg": -1}),
        ("Kinevetem", {"boldog": 2, "@Neville Longbottom": -6, "hirnev": -1})], (1, 5)),
    E("csillagaszat", "tan", "Éjféli csillagászatóra a torony tetején. Nagyon fáradt vagy.", [
        ("Figyelek", {"okos": 4, "egeszseg": -2}),
        ("Elalszom a távcső mellett", {"egeszseg": 3, "okos": -2})]),
    E("roxmorts", "tan", "Roxmortsi hétvége! Mire költöd a pénzed?", [
        ("Mézesfalás – édességek", {"g": -2, "boldog": 7}),
        ("Vajsör a Három Seprűben", {"g": -1, "boldog": 4, "hirnev": 1}),
        ("Spórolok", {"okos": 1})], (3, 7)),
    E("torta", "tan", "Valaki az asztalodnál születésnapot ünnepel, és tortát hoz.", [
        ("Eszem egy szeletet", {"boldog": 4}),
        ("Énekelek neki", {"boldog": 3, "hirnev": 2})]),
    E("atjaro", "tan", "Egy festmény mögött titkos átjárót találsz.", [
        ("Bemegyek", {"varazs": 4, "okos": 2}),
        ("Megjegyzem későbbre", {"okos": 2})]),
    E("beteg", "tan", "Elkaptál valami csúnya varázslónáthát: füst jön a füledből.", [
        ("Elmegyek Madam Pomfreyhez", {"egeszseg": 6, "okos": -2}),
        ("Kibírom órán", {"egeszseg": -6, "okos": 2})]),
    E("binns", "tan", "Mágiatörténeten Binns professzor a kobold-lázadásokról beszél. Órák óta.", [
        ("Jegyzetelek", {"okos": 4, "boldog": -2}),
        ("Szundítok egyet", {"egeszseg": 2, "okos": -1})]),
    E("varangy", "tan", "Egy elsős sír a folyosón, mert elveszett a varangya.", [
        ("Segítek megkeresni", {"hirnev": 3, "boldog": 3}),
        ("Lebegtető bűbájjal leveszem a szekrény tetejéről", {"hirnev": 4, "varazs": 2}, {"varazslat": "lebeg"})], (2, 7)),
    E("tiltottkonyv", "tan", "A könyvtárban néhány diák titokban egy tiltott könyvről suttog.", [
        ("Csatlakozom", {"varazs": 4, "okos": 3, "hirnev": -2}),
        ("Szólok egy prefektusnak", {"hirnev": 3})], (2, 7)),
    E("kandallo", "tan", "Esik az eső. A klubhelyiségben ülsz a kandalló mellett.", [
        ("Olvasok", {"okos": 3, "boldog": 2}),
        ("Robbantós snapszlit játszom", {"boldog": 5})]),
    E("kihivas", "tan", "Egy diák kihív egy gyors párbajra az udvaron.", [
        ("Lefegyverzem!", {"varazs": 4, "hirnev": 5}, {"varazslat": "lefegy"}),
        ("Pajzzsal védekezem", {"varazs": 3, "hirnev": 2}, {"varazslat": "pajzs"}),
        ("Elfutok", {"hirnev": -4, "egeszseg": 1})]),
    E("szurkolas", "tan", "Kviddicsmeccs lesz szombaton! Szurkolsz a házadnak?", [
        ("Arcfestés, zászló, minden!", {"boldog": 5, "hirnev": 1, "kv": 1}),
        ("Inkább tanulok", {"okos": 3})]),
    E("dementor", "tan", "Egy dementor suhan el a tó fölött. Minden jéghideg lesz.", [
        ("Expecto Patronum!", {"varazs": 6, "hirnev": 6}, {"varazslat": "patron"}),
        ("Elfutok", {"boldog": -6, "egeszseg": -2}),
        ("Utána eszem egy csokit", {"boldog": -2, "egeszseg": 1})], (3, 7)),
    E("latin", "tan", "A pincében egy ősi, latin feliratot találsz egy ajtón.", [
        ("Elolvasom", {"varazs": 5, "okos": 3}, {"nyelv": ["Latin", 50]}),
        ("Lemásolom és később kibetűzöm", {"okos": 2}),
        ("Megérintem az ajtót", {"egeszseg": -3, "varazs": 2})]),
    E("hazi", "tan", "Rengeteg a házi feladat. Már a fejed is fáj tőle.", [
        ("Mindet megcsinálom", {"okos": 5, "boldog": -3, "egeszseg": -1}),
        ("Lemásolom valakiét", {"okos": -2, "hirnev": -2, "boldog": 2}),
        ("Csak a felét csinálom meg", {"okos": 2})]),
    # --- bármelyik szünet ---
    E("uresvar", "szunet", "A kastély szinte üres a szünetben. Mit csinálsz?", [
        ("Felfedezem az elhagyott tantermeket", {"okos": 3, "boldog": 3}),
        ("Gyakorlom a varázslatokat", {"varazs": 5}),
        ("Pihenek", {"egeszseg": 4, "boldog": 2})]),
    E("abszol", "szunet", "A szünetben elutazol Londonba, az Abszol útra.", [
        ("Benézek a Czikornyai és Patzába", {"okos": 4, "g": -1}),
        ("Fagyi Florean Fortescue-nál", {"boldog": 5, "g": -1}),
        ("Csak nézelődöm", {"boldog": 3})]),
    E("manovacsora", "szunet", "A házimanók különleges vacsorát főznek a bent maradóknak.", [
        ("Megköszönöm nekik", {"boldog": 4, "hirnev": 1}),
        ("Kétszer is szedek", {"boldog": 5, "egeszseg": 1})]),
    E("halloween", "oszi", "Halloween-i lakoma! Tökök lebegnek a Nagyteremben.", [
        ("Eszem, amíg bírok", {"boldog": 6, "egeszseg": -2}),
        ("Benevezek a tökfaragó versenyre", {"hirnev": 3, "boldog": 3})]),
    E("osziseta", "oszi", "Ködös őszi szünet. A tóparton levelek kavarognak.", [
        ("Sétálok a parton", {"boldog": 4, "egeszseg": 2}),
        ("Hagridnál teázom (kőkemény süti!)", {"boldog": 3, "egeszseg": -1, "okos": 2})]),
    E("karacsony", "teli", "Karácsony reggel ajándékok várnak az ágyad végében! Ki küldhette?", [
        ("Kibontom!", {"boldog": 8}),
        ("Én is ajándékot adok a többieknek", {"g": -2, "boldog": 6, "hirnev": 3})]),
    E("hogolyo", "teli", "Hógolyócsata a kastélyudvaron a Weasley ikrekkel!", [
        ("Bevetem magam!", {"boldog": 6, "egeszseg": -1, "@Fred Weasley": 5, "@George Weasley": 5}),
        ("Elbújok egy szobor mögé", {"boldog": 2})]),
    E("karacsonyfa", "teli", "A Nagyteremben tizenkét hatalmas karácsonyfa áll.", [
        ("Segítek Hagridnak díszíteni", {"boldog": 4, "egeszseg": 1}),
        ("Bűbájjal lebegtetem a díszeket", {"varazs": 3, "hirnev": 2}, {"varazslat": "lebeg"})]),
    E("husvet", "tavaszi", "Húsvéti szünet – de közelednek a vizsgák.", [
        ("Tanulok", {"okos": 6, "boldog": -2}),
        ("Kint napozom", {"boldog": 5, "egeszseg": 2})]),
    E("viragok", "tavaszi", "Virágba borul a Gyógynövénykert.", [
        ("Segítek Bimba professzornak", {"#Pomona Bimba": 5, "okos": 2}),
        ("Csak sétálok", {"boldog": 3})]),
    # --- nyár ---
    E("nyar1", "nyar", "Nyár van. A kastély szinte üres – csak te, néhány tanár és a házimanók.", [
        ("Felfedezem a kastélyt", {"okos": 4, "boldog": 4, "vp": 1}),
        ("Gyakorlom a varázslatokat", {"varazs": 6}),
        ("Sütkérezem a tóparton", {"boldog": 6, "egeszseg": 3})]),
    E("tea", "nyar", "Egy tanár észreveszi, hogy egyedül vagy, és meghív teázni.", [
        ("Elmegyek", {"boldog": 5, "okos": 3, "#Minerva McGalagony": 4}),
        ("Megkérem, tanítson valamit", {"varazs": 4, "vp": 2, "#Minerva McGalagony": 2})]),
    E("tintahal", "nyar", "A tóban az Óriás Tintahal barátságosan kinyújtja feléd a csápját.", [
        ("Megsimogatom", {"boldog": 5, "varazs": 1}),
        ("Kenyérrel etetem", {"boldog": 4})]),
    E("thesztral", "nyar", "Hagrid elvisz a Rengeteg szélére, hogy megmutassa a thesztrálokat.", [
        ("Megyek!", {"varazs": 4, "okos": 3, "egeszseg": -1}),
        ("Inkább maradok", {"egeszseg": 2})], (2, 7)),
    E("vihar", "nyar", "Nyári vihar: villámok cikáznak a torony fölött.", [
        ("Nézem az ablakból", {"boldog": 3}),
        ("Kimegyek gyakorolni a viharba", {"varazs": 5, "egeszseg": -4})]),
    E("dumbledore", "nyar", "Dumbledore megáll melletted a folyosón: „Egyedül, de remélem, nem magányosan.”", [
        ("Elmondom, mi bánt", {"boldog": 6, "#Albus Dumbledore": 6}),
        ("Mosolygok és bólintok", {"boldog": 2, "#Albus Dumbledore": 2})], (1, 6)),
    E("serlegek", "nyar", "Frics 2 galleont ígér, ha kifényesíted a trófeaterem serlegeit.", [
        ("Elvállalom", {"g": 2, "egeszseg": -2}),
        ("Nem, köszönöm", {"boldog": 1})]),
    E("turista", "nyar", "Egy külföldi varázsló eltéved a kastélyban, és nem beszél angolul.", [
        ("Olaszul segítek neki", {"hirnev": 4, "boldog": 3, "g": 1}, {"nyelv": ["Olasz", 50]}),
        ("Spanyolul segítek neki", {"hirnev": 4, "boldog": 3, "g": 1}, {"nyelv": ["Spanyol", 50]}),
        ("Magyarul segítek neki", {"hirnev": 4, "boldog": 3, "g": 1}, {"nyelv": ["Magyar", 50]}),
        ("Kézzel-lábbal mutogatok", {"boldog": 2})]),
    E("level", "nyar", "Levél érkezik egy barátodtól, aki nyárra hazautazott.", [
        ("Hosszan válaszolok", {"boldog": 5}),
        ("Rajzolok is mellé", {"boldog": 4, "okos": 1})]),
]

# Fix, lore szerinti események: (évfolyam, kör az éven belül)
FIX = {
    (1, 0): E("harry", "tan", "Az évnyitón a Süveg sokáig gondolkodik egy sovány, szemüveges fiún… "
                              "„GRIFFENDÉL!” Suttogás mindenhol: ő Harry Potter!", [
        ("Tapsolok a többiekkel", {"boldog": 3}),
        ("Odamegyek bemutatkozni", {"@Harry Potter": 10, "hirnev": 2})]),
    (1, 4): E("troll", "oszi", "Halloween-i lakoma – Mógus berohan: „TROLL! A pincében!” Pánik tör ki.", [
        ("Követem a prefektust a klubhelyiségbe", {"okos": 2}),
        ("Utánanézek, mi történik", {"varazs": 4, "egeszseg": -5, "hirnev": 5})]),
    (1, 6): E("elsomeccs", "tan", "Harry Potter első kviddicsmeccse! A seprűje furcsán rángatózik a levegőben…", [
        ("Lázasan figyelem a tanárokat", {"okos": 3, "#Perselus Piton": -1}),
        ("Szurkolok, ahogy csak bírok", {"boldog": 5, "kv": 2})]),
    (1, 15): E("norbert", "tan", "Hagrid kunyhójának ablakai éjjel is izzanak. Azt beszélik, sárkánytojása van!", [
        ("Megnézem!", {"varazs": 4, "boldog": 4, "egeszseg": -2}),
        ("Inkább nem keveredek bajba", {"okos": 2})]),
    (1, 19): E("hazkupa1", "tan", "Évzáró lakoma: Dumbledore az utolsó pillanatban pontokat ad Griffendélnek – "
                                  "ők nyerik a Házkupát!", [
        ("Ujjongok", {"boldog": 5}),
        ("Ez nem igazságos!", {"hirnev": 2, "boldog": -2})]),
    (2, 3): E("kamra", "tan", "Vérvörös felirat a falon: „A TITKOK KAMRÁJA MEGNYÍLT.”", [
        ("Nyomozni kezdek", {"okos": 4, "varazs": 2, "egeszseg": -2}),
        ("Csak csoportban járok a folyosón", {"egeszseg": 2, "boldog": -2})]),
    (2, 7): E("lockhart", "tan", "Lockhart párbajszakkört tart, és mindenkinek mutogatja a fogsorát.", [
        ("Benevezek", {"varazs": 5, "hirnev": 3, "egeszseg": -2}),
        ("Megkérem, adjon autogramot", {"boldog": 3, "#Gilderoy Lockhart": 6})]),
    (2, 12): E("kove", "tan", "Újabb diákot találtak kővé dermedve. A kastélyt félelem uralja.", [
        ("Meglátogatom a gyengélkedőn", {"boldog": -2, "hirnev": 3}),
        ("A könyvtárban kutatok", {"okos": 5})]),
    (3, 0): E("black", "tan", "Sirius Black megszökött az Azkabanból! A vonaton dementorok kutatnak.", [
        ("Elbújok a fülkében", {"boldog": -4}),
        ("Lupin professzor csokit ad – megeszem", {"boldog": 2, "#Remus Lupin": 5})]),
    (4, 2): E("tusa", "tan", "Dumbledore bejelenti: idén a Roxfortban lesz a Trimágus Tusa! "
                             "Megérkeznek a Beauxbatons és a Durmstrang diákjai.", [
        ("Franciául beszélgetek a beauxbatonsosokkal", {"hirnev": 6, "boldog": 4}, {"nyelv": ["Francia", 50]}),
        ("Németül köszöntöm a durmstrangosokat", {"hirnev": 5, "varazs": 2}, {"nyelv": ["Német", 50]}),
        ("Megpróbálom bedobni a nevem a Serlegbe", {"hirnev": 3, "#Albus Dumbledore": -3}),
        ("Csak nézem a pompát", {"boldog": 3})]),
    (4, 8): E("bal", "teli", "Karácsonyi bál a Nagyteremben! Mindenki dísztalárban érkezik.", [
        ("Veszek egy szép dísztalárt (3 G)", {"g": -3, "hirnev": 6, "boldog": 7}),
        ("Elmegyek a régi talárban", {"boldog": 4, "hirnev": -1}),
        ("Kimaradok", {"okos": 2, "boldog": -3})]),
    (4, 19): E("visszatert", "tan", "A harmadik próba után szomorú hír terjed el. "
                                    "Harry szerint Voldemort visszatért.", [
        ("Hiszek Harrynek", {"varazs": 3, "boldog": -3, "@Harry Potter": 5}),
        ("Ez biztosan csak kitaláció", {"boldog": 1, "okos": -1})]),
    (5, 1): E("umbridge", "tan", "Az új SVK-tanár, Umbridge, rózsaszín pulóverben bejelenti: idén nem lesz varázslás, csak olvasás.", [
        ("Udvariasan tiltakozom", {"hirnev": 4, "#Dolores Umbridge": -10, "egeszseg": -2}),
        ("Csendben olvasok", {"okos": 2, "boldog": -3})]),
    (5, 6): E("ds", "tan", "Valaki suttogva meghív egy titkos csoportba: Dumbledore Serege. Harry tanít varázsolni.", [
        ("Csatlakozom!", {"varazs": 8, "hirnev": 3, "@Harry Potter": 6}),
        ("Túl veszélyes", {"okos": 1})]),
    (5, 19): E("rbf", "tan", "RBF-vizsgák! A Nagyteremben ülsz, előtted a vizsgalap.", [
        ("Felkészülten vágok bele", {"hirnev": 10, "vp": 5, "okos": 3}, {"okos": 60}),
        ("Megpróbálom, amit tudok", {"okos": 3, "hirnev": 2}),
        ("Pánikolok…", {"boldog": -5})]),
    (6, 2): E("lumpsluck", "tan", "Lumpsluck professzor meghív a Lumpsluck Klubba, a „különleges” diákok közé.", [
        ("Elmegyek (kell hozzá hírnév)", {"hirnev": 6, "boldog": 3, "#Horatius Lumpsluck": 8}, {"hirnev": 45}),
        ("Nem érdekel", {"boldog": 1})]),
    (6, 19): E("dumbledorehalal", "tan", "Gyászos éjszaka: Dumbledore professzor meghalt. "
                                         "Mindenki pálcát emel az égre.", [
        ("Felemelem a pálcám", {"boldog": -6, "varazs": 3}),
        ("Megfogadom, hogy harcolni fogok", {"varazs": 5, "boldog": -4, "hirnev": 3})]),
    (7, 0): E("pitonig", "tan", "Az új igazgató Perselus Piton. A Carrow-testvérek tanítanak. A Roxfort sötét hely lett.", [
        ("Titokban ellenállok", {"varazs": 5, "egeszseg": -4, "hirnev": 4}),
        ("Meghúzom magam", {"egeszseg": 2, "boldog": -4})]),
    (7, 18): E("ravasz", "tan", "RAVASZ-vizsgák! Ez dönti el a jövődet.", [
        ("Felkészülten vágok bele", {"hirnev": 12, "vp": 8, "okos": 4}, {"okos": 75}),
        ("Megpróbálom, amit tudok", {"okos": 3, "hirnev": 3})]),
    (7, 19): E("csata", "tan", "Voldemort serege megtámadja a Roxfortot! Kezdődik a roxforti csata.", [
        ("Harcolok a kastélyért!", {"varazs": 10, "hirnev": 15, "egeszseg": -15}),
        ("A kisebbeket menekítem", {"hirnev": 10, "boldog": 5, "egeszseg": -5}),
        ("Gyógyítom a sebesülteket", {"hirnev": 8, "egeszseg": -3, "okos": 3})]),
}
BARAT_T = [
    ("{n} meghív, hogy nézzétek meg együtt a csillagokat a toronyból.", [
        ("Megyek!", {"boldog": 4, "@": 6}), ("Inkább tanulok", {"okos": 3, "@": -3})]),
    ("{n} segítséget kér a házi feladatához.", [
        ("Segítek", {"okos": 2, "@": 7}), ("Most nem érek rá", {"@": -5})]),
    ("{n} talált egy rejtett folyosót, és csak neked árulja el.", [
        ("Felfedezzük együtt!", {"boldog": 3, "varazs": 2, "@": 5}), ("Szólok egy tanárnak", {"hirnev": 2, "@": -8})]),
]
RIVAL_T = [
    ("{n} gúnyolódik rajtad a folyosón, mindenki előtt.", [
        ("Visszaszólok", {"hirnev": 3, "boldog": 2, "@": -5}), ("Elsétálok", {"boldog": -3}),
        ("Megpróbálok beszélni vele", {"@": 8, "okos": 1})]),
    ("{n} elrejti a tankönyvedet óra előtt.", [
        ("Megkeresem nyugodtan", {"okos": 2, "boldog": -2}), ("Bosszút állok", {"boldog": 4, "hirnev": -2, "@": -6})]),
    ("{n} éjféli párbajra hív a Trófeaterembe.", [
        ("Elfogadom! ⚔", {"parbaj": "@"}), ("Nem megyek – biztos csapda", {"okos": 3})]),
]


# ---------- ÚJ VARÁZSLATOK (5. kör) ----------
VARAZSLATOK.extend([
    {"id": "botl", "ev": 1, "nev": "Botlasztó ártás", "kat": "Párbaj", "ar": 3, "leiras": "Locomotor Mortis! Összeragasztja a lábakat."},
    {"id": "ragaszt", "ev": 1, "nev": "Ragasztó bűbáj", "kat": "Mindennapi", "ar": 2, "leiras": "Bármit bárhová odaragaszt."},
    {"id": "tisztit", "ev": 1, "nev": "Tisztító bűbáj", "kat": "Mindennapi", "ar": 2, "leiras": "Suvickus! Ragyog minden."},
    {"id": "kigyo", "ev": 2, "nev": "Kígyóidéző bűbáj", "kat": "Párbaj", "ar": 5, "leiras": "Serpensortia! Kígyó csap elő a pálcából."},
    {"id": "szarit", "ev": 2, "nev": "Szárító bűbáj", "kat": "Mindennapi", "ar": 2, "leiras": "Egy pillanat alatt megszárít bármit."},
    {"id": "gyogyn2", "ev": 2, "nev": "Gyógynövénytan II.", "kat": "Óra", "ar": 5, "leiras": "Mandragóra és ördöghurok – jobb jegy."},
    {"id": "kotozo", "ev": 3, "nev": "Kötöző bűbáj", "kat": "Párbaj", "ar": 5, "leiras": "Incarcerous! Kötelek fonják körbe az ellenfelet."},
    {"id": "vizfak", "ev": 3, "nev": "Vízfakasztó bűbáj", "kat": "Mindennapi", "ar": 3, "leiras": "Aguamenti! Víz spriccel a pálcából."},
    {"id": "vidam", "ev": 3, "nev": "Vidámító bűbáj", "kat": "Mindennapi", "ar": 4, "leiras": "Jókedvre deríti, akit eltalál."},
    {"id": "csill2", "ev": 3, "nev": "Csillagászat II.", "kat": "Óra", "ar": 5, "leiras": "Bolygók és csillagképek – jobb jegy."},
    {"id": "tuz", "ev": 4, "nev": "Tűzgyújtó bűbáj", "kat": "Párbaj", "ar": 6, "leiras": "Incendio! Lángok csapnak fel."},
    {"id": "fog", "ev": 4, "nev": "Fognövesztő ártás", "kat": "Párbaj", "ar": 4, "leiras": "Densaugeo! Megnőnek az ellenfél fogai."},
    {"id": "hangos", "ev": 4, "nev": "Hangosító bűbáj", "kat": "Mindennapi", "ar": 3, "leiras": "Sonorus! Mindenki hallja a hangod."},
    {"id": "irany", "ev": 4, "nev": "Iránymutató bűbáj", "kat": "Mindennapi", "ar": 3, "leiras": "A pálca mindig északra mutat."},
    {"id": "atvaltIII", "ev": 4, "nev": "Átváltoztatás III.", "kat": "Óra", "ar": 6, "leiras": "Állatból tárgy – jobb jegy."},
    {"id": "kocsonya", "ev": 5, "nev": "Kocsonyaláb-rontás", "kat": "Párbaj", "ar": 6, "leiras": "Az ellenfél lába kocsonyává válik."},
    {"id": "okklu", "ev": 5, "nev": "Okklumencia", "kat": "Védekezés", "ar": 9, "leiras": "Lezárja az elmédet a kíváncsiak elől."},
    {"id": "bajital3", "ev": 5, "nev": "Bájitalfőzés III.", "kat": "Óra", "ar": 6, "leiras": "Erősítő főzet és társai – jobb jegy."},
    {"id": "titkpergamen", "ev": 5, "nev": "Titkos pergamen-bűbáj", "kat": "Mindennapi", "ar": 4, "leiras": "Csak te tudod elolvasni az üzeneteidet."},
    {"id": "levicorpus", "ev": 6, "nev": "Levicorpus", "kat": "Párbaj", "ar": 7, "leiras": "Bokánál fogva felrántja az ellenfelet."},
    {"id": "muffliato", "ev": 6, "nev": "Muffliato", "kat": "Mindennapi", "ar": 5, "leiras": "Zúgást kelt a hallgatózók fülében."},
    {"id": "felix", "ev": 6, "nev": "Bájitalfőzés IV. (Felix Felicis)", "kat": "Óra", "ar": 9, "leiras": "A folyékony szerencse – kiváló jegy."},
    {"id": "pmester", "ev": 7, "nev": "Pálcamágia mestere", "kat": "Párbaj", "ar": 12, "leiras": "A legerősebb párbaj-átkok."},
    {"id": "gemino", "ev": 7, "nev": "Megkettőző bűbáj", "kat": "Mindennapi", "ar": 6, "leiras": "Gemino! Lemásol bármit."},
    {"id": "nagygyogy", "ev": 7, "nev": "Nagy gyógyító bűbáj", "kat": "Védekezés", "ar": 9, "leiras": "Súlyos sebeket is begyógyít."},
])
VARAZS_NEV.update({v["id"]: v["nev"] for v in VARAZSLATOK})

# Párbajban: (típus, erő). átok (tamad) > trükk (trukk) > pajzs > átok
PARBAJ_TIP = {"lefegy": ("trukk", 12), "botl": ("trukk", 9), "csikl": ("trukk", 8), "kigyo": ("tamad", 14),
              "pajzs": ("pajzs", 0), "kotozo": ("trukk", 14), "tuz": ("tamad", 18), "fog": ("trukk", 12),
              "akadaly": ("trukk", 14), "robbant": ("tamad", 26), "kabit": ("tamad", 22), "kocsonya": ("trukk", 16),
              "levicorpus": ("trukk", 18), "nema": ("tamad", 30), "gyogy": ("gyogy", 20), "pmester": ("tamad", 34),
              "protmax": ("pajzs", 0), "nagygyogy": ("gyogy", 35)}
TIP_NEV = {"tamad": "átok", "trukk": "trükk", "pajzs": "pajzs", "kiter": "kitérés", "gyogy": "gyógyítás"}
TIP_SZIN = {"tamad": "#ff5a3c", "trukk": "#c77dff", "pajzs": "#7fc8ff", "gyogy": "#7dff9a", "kiter": "#ffffff"}
ELLEN_VARAZS = [("Szikraszórás", "tamad", 8, 1), ("Botlasztó ártás", "trukk", 9, 1), ("Lefegyverzés", "trukk", 12, 1),
                ("Kitérés", "kiter", 0, 1), ("Protego", "pajzs", 0, 2), ("Csiklandozó bűbáj", "trukk", 8, 2),
                ("Kígyóidéző bűbáj", "tamad", 14, 2), ("Kötöző bűbáj", "trukk", 14, 3), ("Tűzgyújtó bűbáj", "tamad", 18, 4),
                ("Kábítás", "tamad", 20, 5), ("Robbantó átok", "tamad", 24, 5), ("Levicorpus", "trukk", 18, 6)]
PARBAJ_IDO = 7.0       # ennyi másodperc van dönteni egy körben

# ---------- KVIDDICS ----------
POSZTOK = ("Hajtó", "Terelő", "Őrző", "Fogó")
MECCS_KOROK = (6, 11, 15, 18)      # ezekben a körökben van meccs az évben
KULONLEGES = {"Hajtó": "Lövés kapura!", "Terelő": "Gurkót az ellenfélre!", "Őrző": "Vetődés!", "Fogó": "Cikesz-hajsza!"}
LEE = ["Lee Jordan: „Micsoda passz! A közönség tombol!”", "Lee Jordan: „Egy gurkó süvít el a fejek fölött!”",
       "Lee Jordan: „Szép csel! …bocsánat, McGalagony professzor!”", "Lee Jordan: „Esik az eső, de senki sem lassít!”",
       "Lee Jordan: „A hajtók egymást kergetik a pálya közepén!”", "Lee Jordan: „Ez szabálytalan volt! …vagy mégsem?”"]

# ---------- BIZONYÍTVÁNY ----------
TARGYAK_ALAP = ["Átváltoztatástan", "Bűbájtan", "Bájitaltan", "Sötét varázslatok kivédése",
                "Gyógynövénytan", "Csillagászat", "Mágiatörténet"]
JEGYEK = [(85, "K", "Kiváló"), (70, "V", "Várakozáson felüli"), (55, "E", "Elfogadható"),
          (40, "H", "Hitvány"), (25, "B", "Borzalmas"), (0, "T", "Troll")]
JEGY_ERTEK = {"K": 6, "V": 5, "E": 4, "H": 3, "B": 2, "T": 1}
JEGY_SZIN = {"K": "#2f6b2a", "V": "#557a22", "E": "#a07818", "H": "#a8582a", "B": "#8b1e1e", "T": "#4a0f0f"}


def aktiv_targyak(ev):
    t = list(TARGYAK_ALAP)
    if ev == 1:
        t.append("Repülés")
    if ev >= 3:
        t.append("Legendás lények gondozása")
    return t


def jegy(p):
    for hatar, betu, nev in JEGYEK:
        if p >= hatar:
            return betu, nev
    return "T", "Troll"


def atlag_betu(a):
    return min(JEGY_ERTEK, key=lambda b: abs(JEGY_ERTEK[b] - a))


# ---------- KÖZÖS FÓKUSZFA (4 ág × 8 sor, évente nyílik) ----------
KOZOS_ADAT = [   # (név, kör, hatás, oszlop, sor)
    ("Jegyzetelés művészete", 2, {"okos": 4, "j:Mágiatörténet": 5}, 0, 0),
    ("Könyvtári bérlet", 3, {"okos": 6}, 0, 1),
    ("Tanulócsoport", 3, {"okos": 5, "boldog": 3, "kapcs": 4}, 0, 2),
    ("IDŐNYERŐ (+1 akció/kör)", 5, {"akcio": 1}, 0, 3),
    ("Éjszakai tanulás", 4, {"okos": 8, "egeszseg": -3}, 0, 4),
    ("RBF-felkészítő", 5, {"okos": 10, "hirnev": 3}, 0, 5),
    ("Tudományos dolgozat", 6, {"okos": 10, "hirnev": 6, "g": 5}, 0, 6),
    ("RAVASZ-mester", 7, {"okos": 15, "hirnev": 10}, 0, 7),
    ("Pálcaforgatás", 2, {"varazs": 4}, 1, 0),
    ("Gyakorlóterem", 3, {"varazs": 6}, 1, 1),
    ("Párbajtréning", 3, {"varazs": 5, "egeszseg": 3}, 1, 2),
    ("A Szükség Szobája", 4, {"varazs": 8, "vp": 2}, 1, 3),
    ("Néma gyakorlás", 5, {"varazs": 10}, 1, 4),
    ("Patrónus-edzés", 5, {"varazs": 10, "boldog": 3}, 1, 5),
    ("Pálcamester tanítványa", 6, {"varazs": 12, "vp": 4}, 1, 6),
    ("Nagy varázsló", 7, {"varazs": 18, "hirnev": 8}, 1, 7),
    ("Kedves szomszéd", 2, {"boldog": 4, "kapcs": 6}, 2, 0),
    ("NAPIREND (+1 akció/kör)", 3, {"akcio": 1}, 2, 1),
    ("Klubhelyiségi esték", 3, {"boldog": 6, "kapcs": 5}, 2, 2),
    ("Roxmortsi hétvégék", 4, {"boldog": 8}, 2, 3),
    ("Házimanó-barátság", 4, {"egeszseg": 6, "boldog": 4}, 2, 4),
    ("Mindenki ismer", 5, {"hirnev": 10, "kapcs": 8}, 2, 5),
    ("MINDENRE VAN IDŐM (+1 akció)", 6, {"akcio": 1}, 2, 6),
    ("Örök barátság", 7, {"boldog": 15, "kapcs": 15}, 2, 7),
    ("Zsebpénz-terv", 2, {"g": 3}, 3, 0),
    ("Seprűnyél-tudás", 3, {"kv": 6}, 3, 1),
    ("Kis vállalkozás", 3, {"g": 6}, 3, 2),
    ("Kviddics-sztár", 4, {"kv": 10, "hirnev": 5}, 3, 3),
    ("Cikk a Reggeli Prófétában", 4, {"hirnev": 10}, 3, 4),
    ("Befektetés a Gringottsban", 5, {"g": 15}, 3, 5),
    ("Híres diák", 6, {"hirnev": 15, "g": 5}, 3, 6),
    ("Legenda a Roxfortban", 7, {"hirnev": 20, "vp": 5}, 3, 7),
]
KOZOS_AGAK = ["Tanulás", "Varázslás", "Élet és barátok", "Hírnév és pénz"]
KOZOS_EV = [1, 1, 2, 3, 4, 5, 6, 7]


def kozos_fa():
    fa = []
    hely = {}
    for i, (nev, kor, hatas, osz, sor) in enumerate(KOZOS_ADAT):
        hely[(osz, sor)] = f"k{i}"
        fa.append({"id": f"k{i}", "nev": nev, "kor": kor, "x": 10 + osz * 190, "y": 40 + sor * 105,
                   "elo": [hely[(osz, sor - 1)]] if sor else [], "hatas": dict(hatas),
                   "ar": FOKUSZ_AR[kor], "ev": KOZOS_EV[sor]})
    return fa


KOZOS_FA = kozos_fa()

# ---------- ÚJ ESEMÉNYEK (5. kör) ----------
# Esélyes válasz: {"esely": 50, "jo": {...}, "rossz": {...}}; párbaj: {"parbaj": "?"} (? = valamelyik riválisod)
ESEMENYEK.extend([
    E("kovérdama", "tan", "Egy idősebb diák fogad veled: be tudsz-e jutni jelszó nélkül a Kövér Dáma mögé?", [
        ("Megpróbálom!", {"esely": 50, "jo": {"hirnev": 6, "boldog": 4}, "rossz": {"hirnev": -3, "egeszseg": -2}}),
        ("Nem vagyok bolond", {"okos": 1})]),
    E("korte", "tan", "Azt hallod, ha megcsiklandozod a körtét egy festményen, kinyílik a konyha.", [
        ("Megcsiklandozom!", {"boldog": 6, "egeszseg": 2}),
        ("Biztos csak vicc", {"okos": 1})]),
    E("kopogtato", "tan", "Egy beszélő ajtókopogtató rejtvényt ad: „Mi volt előbb: a főnix vagy a láng?”", [
        ("„A körnek nincs kezdete.”", {"okos": 5, "hirnev": 2}, {"okos": 55}),
        ("„A főnix!” – tippelem", {"esely": 30, "jo": {"okos": 3, "boldog": 3}, "rossz": {"boldog": -2}}),
        ("Megvárom, míg más megfejti", {"boldog": -1})]),
    E("seprukolcson", "tan", "Egy csapattag kölcsönadja a seprűjét egy körre a pálya fölött.", [
        ("Repülök egy kört!", {"esely": 70, "jo": {"kv": 6, "boldog": 5}, "rossz": {"egeszseg": -8, "kv": 2}}),
        ("Köszi, inkább nem", {"okos": 1})]),
    E("folyosoparbaj", "tan", "Valaki nagyképűen kihív párbajra a folyosón, mindenki szeme láttára!", [
        ("Elfogadom! ⚔", {"parbaj": "?"}),
        ("Elsétálok", {"hirnev": -3}),
        ("Szólok egy tanárnak", {"okos": 1, "hirnev": -1})]),
    E("parbajverseny", "tan", "Flitwick professzor párbajversenyt rendez. A győztes házpontokat kap!", [
        ("Benevezek! ⚔", {"parbaj": "Párbajbajnok-jelölt"}),
        ("Szurkolok a lelátóról", {"boldog": 3})], (2, 7)),
    E("rokazo", "tan", "A Weasley ikrek rajtad próbálnák ki legújabb találmányukat, a Rókázó Rágót.", [
        ("Kipróbálom!", {"esely": 50, "jo": {"boldog": 6, "@Fred Weasley": 5}, "rossz": {"egeszseg": -5, "boldog": 2}}),
        ("Kösz, nem", {"okos": 1})], (2, 7)),
    E("hippogriff", "tan", "Legendás lények óráján egy büszke hippogriff előtt állsz.", [
        ("Mélyen meghajolok", {"varazs": 3, "boldog": 5, "j:Legendás lények gondozása": 6}),
        ("Megsimogatom köszönés nélkül", {"esely": 30, "jo": {"hirnev": 4}, "rossz": {"egeszseg": -10}})], (3, 7)),
    E("rivallo", "tan", "Valaki rivallót kapott a reggelinél – az egész Nagyterem visszhangzik.", [
        ("Nevetek", {"boldog": 3}),
        ("Megvigasztalom", {"hirnev": 2, "boldog": 1, "kapcs": 4})]),
    E("szukseg", "tan", "Háromszor elsétálsz egy fal előtt, és megjelenik egy ajtó: a Szükség Szobája!", [
        ("Bemegyek", {"varazs": 5, "okos": 3, "vp": 1}),
        ("Megjegyzem a helyét", {"okos": 2})], (2, 7)),
    E("szurkehol", "tan", "A Szürke Hölgy szomorúan lebeg a Hollóhát-torony folyosóján.", [
        ("Megkérdezem, mi bántja", {"okos": 3, "boldog": 2}),
        ("Csendben továbbmegyek", {"egeszseg": 1})]),
    E("bajitalverseny", "tan", "Bájitalfőző verseny! A győztes egy üvegcse Felix Felicist kap.", [
        ("Indulok!", {"esely": 40, "jo": {"okos": 5, "hirnev": 6, "vp": 3, "j:Bájitaltan": 8}, "rossz": {"okos": 2, "boldog": -2}}),
        ("Inkább segítek egy barátomnak", {"kapcs": 6, "j:Bájitaltan": 3})], (2, 7)),
    E("sepruverseny", "tan", "Titkos seprűverseny a tó fölött – ki ér át előbb a túlpartra?", [
        ("Benevezek!", {"esely": 50, "jo": {"kv": 5, "hirnev": 5}, "rossz": {"egeszseg": -4, "kv": 2}}),
        ("Nézem a partról", {"boldog": 2})], (2, 7)),
    E("harmadikemelet", "tan", "Eltévedsz a harmadik emeleten, a tiltott folyosón. Morgást hallasz egy ajtó mögül…", [
        ("Elfutok!", {"egeszseg": -1, "okos": 2}),
        ("Belesek a kulcslyukon", {"esely": 50, "jo": {"varazs": 4, "okos": 3}, "rossz": {"egeszseg": -6, "boldog": -3}})], (1, 1)),
    E("pontlevonas", "tan", "Egy tanár 20 pontot von le a házadtól, mert hangoskodtál.", [
        ("Bocsánatot kérek", {"hirnev": -2}),
        ("Vitatkozom vele", {"esely": 30, "jo": {"hirnev": 4}, "rossz": {"hirnev": -6}})]),
    E("legjobbjegy", "tan", "Ma te írtad a legjobb dolgozatot az egész évfolyamon!", [
        ("Örülök!", {"boldog": 5, "okos": 2, "j:Bűbájtan": 5}),
        ("Megmutatom a barátaimnak", {"hirnev": 3, "kapcs": 3})]),
    E("kartyak", "tan", "Csokibéka-kártyákat cserélgettek. Neked még hiányzik Agrippa!", [
        ("Cserélek érte hármat", {"boldog": 4}),
        ("Veszek egy új dobozt (1 G)", {"g": -1, "esely": 25, "jo": {"boldog": 9, "hirnev": 2}, "rossz": {"boldog": 2}})]),
    E("mumus", "tan", "Egy régi szekrényből mumus ugrik elő!", [
        ("Riddikulusz!", {"varazs": 5, "boldog": 4, "j:Sötét varázslatok kivédése": 5}, {"varazslat": "riddik"}),
        ("Becsapom az ajtót", {"boldog": -2})], (3, 7)),
    E("patkany", "tan", "Egy kövér patkány szalad át a klubhelyiségen. Mintha hiányozna az egyik ujja…", [
        ("Utánaeredek", {"esely": 30, "jo": {"okos": 4, "varazs": 2}, "rossz": {"egeszseg": -2}}),
        ("Nem foglalkozom vele", {"boldog": 1})], (1, 3)),
    E("elsoho", "tan", "Leesett az első hó! A kastélyudvar fehérbe borult.", [
        ("Bűbájjal megmozdítok egy hóembert", {"varazs": 3, "boldog": 5}, {"varazslat": "lebeg"}),
        ("Hógolyózom", {"boldog": 5, "egeszseg": -1})]),
    E("ropdolgozat", "tan", "Váratlan röpdolgozat átváltoztatástanból!", [
        ("Megoldom, tudom az anyagot", {"okos": 3, "#Minerva McGalagony": 3, "j:Átváltoztatástan": 7}, {"varazslat": "atvalt"}),
        ("Tippelek", {"esely": 40, "jo": {"j:Átváltoztatástan": 4}, "rossz": {"j:Átváltoztatástan": -6, "boldog": -2}})]),
    E("puska", "tan", "Valaki puskát ajánl a holnapi bájitaltan-dolgozathoz.", [
        ("Elfogadom", {"esely": 60, "jo": {"j:Bájitaltan": 8}, "rossz": {"j:Bájitaltan": -10, "hirnev": -5, "#Perselus Piton": -8}}),
        ("Nem kell, inkább tanulok", {"j:Bájitaltan": 4, "boldog": -1})]),
    E("luna", "tan", "Luna Lovegood a nargliokról és a szürcsapókról mesél neked.", [
        ("Kíváncsian hallgatom", {"@Luna Lovegood": 8, "boldog": 3}),
        ("Furcsán nézek rá", {"@Luna Lovegood": -4})], (2, 7)),
    E("fawkes", "tan", "Egy gyönyörű főnix ül az igazgatói iroda melletti ablakpárkányon.", [
        ("Óvatosan odamegyek", {"boldog": 5, "varazs": 2}),
        ("Csak csodálom", {"boldog": 3})], (1, 6)),
    E("tiltottreszleg", "tan", "Éjjel belopóznál a könyvtár tiltott részlegébe.", [
        ("Megpróbálom", {"esely": 50, "jo": {"varazs": 6, "okos": 4}, "rossz": {"hirnev": -5, "#Minerva McGalagony": -5}}),
        ("Engedélyt kérek egy tanártól", {"okos": 3}, {"okos": 60})]),
    E("esosedzes", "tan", "Szakad az eső, de a kviddicsedzés nem marad el!", [
        ("Ott vagyok!", {"kv": 4, "egeszseg": -2}),
        ("Lógok", {"kv": -2, "boldog": 2})]),
    E("tunderek", "tan", "Valaki elengedett egy csapat csintalan tündért a tanteremben!", [
        ("Bűbájjal megállítom őket", {"varazs": 4, "hirnev": 3}),
        ("Bebújok a pad alá", {"egeszseg": 1})], (2, 7)),
    E("titkosuzenet", "tan", "A padod alá valaki titkos üzenetet ragasztott: „Éjfélkor a bagolyházban.”", [
        ("Elmegyek", {"esely": 60, "jo": {"boldog": 6, "kapcs": 8}, "rossz": {"hirnev": -3, "egeszseg": -2}}),
        ("Nem megyek", {"okos": 1})]),
    E("gyakorlas", "tan", "Az üres tanteremben senki sem zavar. Gyakorolhatsz egy kicsit.", [
        ("Párbaj-gyakorlás egy bábun ⚔", {"parbaj": "Gyakorlóbábu"}),
        ("Átnézem a jegyzeteimet", {"okos": 3, "j:Bűbájtan": 3})]),
    E("szunetparbaj", "szunet", "A bentmaradók párbajbajnokságot rendeznek a Nagyteremben.", [
        ("Indulok! ⚔", {"parbaj": "Bentmaradt diák"}),
        ("Szurkolok", {"boldog": 2})]),
    E("pulover", "teli", "Karácsonyra egy kézzel kötött pulóvert kapsz, nagy betűvel az elején!", [
        ("Rögtön felveszem", {"boldog": 7}),
        ("Köszönőlevelet írok", {"boldog": 4, "kapcs": 5})]),
    E("csokitojas", "tavaszi", "Húsvéti csokitojás-keresés a kastélyban!", [
        ("Bűbájjal keresem", {"boldog": 5, "varazs": 2}),
        ("Kézzel keresem", {"esely": 50, "jo": {"boldog": 7}, "rossz": {"boldog": 2}})]),
    E("szentjanos", "nyar", "Nyári éjszaka: szentjánosbogarak táncolnak a tó fölött.", [
        ("Nézem őket", {"boldog": 5}),
        ("Lerajzolom", {"boldog": 3, "okos": 2})]),
    E("nyarikonyvtar", "nyar", "Egész nap a könyvtárban olvasol – Madam Cvikker most az egyszer mosolyog.", [
        ("Bájitaltan-könyvet olvasok", {"okos": 3, "j:Bájitaltan": 5}),
        ("Átváltoztatástan-könyvet olvasok", {"okos": 3, "j:Átváltoztatástan": 5})]),
    E("nyarikviddics", "nyar", "Néhány ottmaradt tanárral kviddicseztek egy nyári délutánon.", [
        ("Beállok fogónak", {"kv": 6, "boldog": 4}),
        ("Inkább bíró leszek", {"boldog": 3, "hirnev": 1})]),
    E("pincetakaritas", "nyar", "Frics nyári munkát ajánl: 3 galleon a pincék kitakarításáért.", [
        ("Elvállalom", {"g": 3, "egeszseg": -3}),
        ("Nem, köszönöm", {"boldog": 1})]),
    E("nyariparbaj", "nyar", "Egy tanár felajánlja, hogy megtanít párbajozni a nyári szünetben.", [
        ("Igen! Próbapárbaj ⚔", {"parbaj": "Gyakorlóbábu"}),
        ("Inkább pihenek", {"egeszseg": 3})]),
])


# ================= 6. KÖR: "NINCS UNALOM" =================
VARAZSLATOK.append({"id": "kiabrand", "ev": 3, "nev": "Kiábrándító bűbáj", "kat": "Mindennapi", "ar": 5,
                    "leiras": "Szinte láthatatlanná válsz – lopakodásnál nagyon hasznos!"})
VARAZS_NEV["kiabrand"] = "Kiábrándító bűbáj"

# --- nyelvek haszna ---
NYELV_HASZON = {
    "Német": "Bájitaltan-jegy könnyebb (régi német főzetkönyvek) + Durmstrang-esemény",
    "Francia": "Könyveid franciául is megjelennek: +10 G könyvenként + Beauxbatons-esemény",
    "Olasz": "Olasz pálcaboltos ismerősök: az Abszol úton 1 G-vel olcsóbb minden 3 G feletti tárgy",
    "Spanyol": "Minden munka +1 G-t hoz (külföldi turisták)",
    "Kínai": "Csillagászat- és Gyógynövénytan-jegy könnyebb (ősi kínai csillag- és növénytan)",
    "Latin": "Minden varázslat 1 VP-vel olcsóbb + Bűbájtan-jegy könnyebb",
    "Magyar": "Legendás lények-jegy könnyebb + a 4. évben a magyar mennydörgő sárkány esemény",
}

# --- időjárás ---
IDOJARAS = {"napos": "☀ napos", "esos": "eső", "kodos": "köd", "havas": "havazás", "viharos": "vihar"}


def idojaras_sorsol(honap):
    if honap in (12, 1, 2):
        return random.choice(["havas", "havas", "kodos", "viharos", "napos"])
    if honap in (6, 7, 8):
        return random.choice(["napos", "napos", "napos", "viharos", "esos"])
    if honap in (3, 4, 5):
        return random.choice(["napos", "esos", "esos", "napos", "kodos"])
    return random.choice(["esos", "kodos", "napos", "viharos", "esos"])


# --- titkos helyek ---
HELYEK = {
    "konyha": ("A konyha", "A házimanók etetnek: +4 Egészség, +3 Boldogság", {"egeszseg": 4, "boldog": 3}),
    "szukseg": ("A Szükség Szobája", "Gyakorlás bárki szeme elől: +5 Varázserő", {"varazs": 5}),
    "tiltott": ("A tiltott részleg", "Titkos könyvek: +4 Okosság, +3 Varázserő (de 20%: lebukás!)", {"okos": 4, "varazs": 3}),
    "szellemszallas": ("A Szellemszállás", "Titkos találkozóhely a barátokkal: +4 Boldogság, +5 kapcsolat", {"boldog": 4, "kapcs": 5}),
    "tisztas": ("Rejtett tisztás a Rengetegben", "Csodás nyugalom: +6 Boldogság, +3 Egészség", {"boldog": 6, "egeszseg": 3}),
    "kamra": ("A Titkok Kamrája", "Ősi, félelmetes mágia: +7 Varázserő, -2 Boldogság", {"varazs": 7, "boldog": -2}),
}

# --- érmek (achievementek): (id, név, leírás, feltétel) ---
EREMEK = [
    ("parbaj1", "Első győzelem", "Nyerj meg egy párbajt", lambda A: A["szamlalo"].get("parbaj", 0) >= 1),
    ("parbaj10", "Párbajbajnok", "Nyerj meg 10 párbajt", lambda A: A["szamlalo"].get("parbaj", 0) >= 10),
    ("meccs1", "Első kviddicsgyőzelem", "Nyerj meg egy meccset", lambda A: A["szamlalo"].get("meccs", 0) >= 1),
    ("meccs5", "Kviddicslegenda", "Nyerj meg 5 meccset", lambda A: A["szamlalo"].get("meccs", 0) >= 5),
    ("bajital", "Kis bájitalmester", "Főzz egy legalább 90%-os bájitalt", lambda A: A["szamlalo"].get("bajital90", 0) >= 1),
    ("rengeteg3", "Rengeteg-járó", "Fedezd fel háromszor a Tiltott Rengeteget", lambda A: A["szamlalo"].get("rengeteg", 0) >= 3),
    ("lopak", "Árnyék", "Jusson el lopakodva a tiltott részlegig", lambda A: A["szamlalo"].get("lopak", 0) >= 1),
    ("rejtely1", "Nyomozó", "Fejts meg egy rejtélyt", lambda A: A["szamlalo"].get("rejtely", 0) >= 1),
    ("rejtely3", "Roxforti Sherlock", "Fejts meg 3 rejtélyt", lambda A: A["szamlalo"].get("rejtely", 0) >= 3),
    ("hazkupa", "Házkupa-győztes", "Nyerje meg a házad a Házkupát", lambda A: A["szamlalo"].get("hazkupa", 0) >= 1),
    ("kivalo", "Első Kiváló", "Szerezz egy K jegyet", lambda A: any(v >= 85 for v in A["jegy"].values())),
    ("fonix", "A főnix barátja", "Legyen főnixed", lambda A: "fonix" in A["szoba"]),
    ("allatkert", "Állatkert", "Legyen macskád, bagolyod és varangyod", lambda A: {"macska", "bagoly", "varangy"} <= set(A["szoba"])),
    ("iro", "Író", "Jelenjen meg egy könyved", lambda A: A["konyvek"] >= 1),
    ("gazdag", "Gringotts kedvence", "Legyen összesen 200 galleonod", lambda A: A["penz"]["erszeny"] + A["penz"]["szef"] >= 200),
    ("barat5", "Népszerű", "Legyen 5 barátod", lambda A: sum(1 for v in A["diak"].values() if v >= 20) >= 5),
    ("tanar80", "A tanár kedvence", "Legyen 80 pontod egy tanárnál", lambda A: any(v >= 80 for v in A["tanar"].values())),
    ("nyelv", "Nyelvzseni", "Tanulj meg folyékonyan egy idegen nyelvet", lambda A: A["szamlalo"].get("nyelv100", 0) >= 1),
    ("varazs20", "Varázskönyv", "Tanulj meg 20 varázslatot", lambda A: len(A["varazs"]) >= 20),
    ("fokusz30", "Fókuszmester", "Végezz el 30 fókuszt", lambda A: len(A["fokusz"]["kesz"]) + len(A["fokusz2"]["kesz"]) >= 30),
    ("prefektus", "Prefektus", "Legyél prefektus", lambda A: A.get("rang") in ("Prefektus", "Iskolaelső")),
    ("helyek", "Kastélyfelfedező", "Fedezz fel 4 titkos helyet", lambda A: len(A["helyek"]) >= 4),
    ("parbajkupa", "Ezüst Pálca-kupa", "Nyerd meg az Iskolai Párbajversenyt",
     lambda A: A["szamlalo"].get("verseny", 0) >= 1),
    ("corvin", "Az ellenség legyőzője", "Győzd le Corvin Hale-t párbajban", lambda A: A["szamlalo"].get("corvin", 0) >= 1),
]

# --- évenkénti rejtélyek (saját történetek) ---
REJTELY_KOROK = (1, 5, 10, 13)      # nyomok ezekben a körökben
REJTELY_VADOLAS = 17                # ekkor kell megnevezni a tettest
REJTELYEK = {
    1: {"cim": "Az eltűnt pálcák", "intro": "Éjjelente pálcák tűnnek el a hálótermekből!",
        "gyanu": ["Frics, a gondnok", "Hóborc, a kopogószellem", "Silas Crane, egy hetedéves", "Pipp, egy házimanó"], "tettes": 1,
        "nyomok": ["A tetthelyen nincsenek lábnyomok – mintha a tettes lebegett volna.",
                   "Valaki kuncogást hallott a mennyezet felől.",
                   "Az egyik pálcát a Nagyterem csillárjának tetején találták meg.",
                   "Frics egész éjjel Mrs. Norrist kereste – többen látták."]},
    2: {"cim": "Az üres festmények", "intro": "A kastély festményeiből eltűnnek az alakok!",
        "gyanu": ["A Szürke Hölgy", "Aurelio, egy festő szelleme", "Tobias Wren, egy másodéves", "A Kövér Dáma"], "tettes": 1,
        "nyomok": ["A keretekben friss festék szaga terjeng.",
                   "A toronyban egy régi ecsetet találnak, rajta egy „A” betűs monogram.",
                   "A Kövér Dáma egész héten a saját képében ült – sokan látták.",
                   "Tobias egész héten a gyengélkedőn feküdt."]},
    3: {"cim": "Az ellopott vizsgakérdések", "intro": "Valaki ellopta a vizsgakérdéseket a tanáriból!",
        "gyanu": ["Iris Vane, egy hollóhátas", "Hóborc", "Pipp, a házimanó", "Rufus Marsh, egy hatodéves griffendéles"], "tettes": 3,
        "nyomok": ["A tanári ajtókilincsén vörös-arany sálfoszlány akadt fenn.",
                   "A tettes magas lehetett: a legfelső polcról vitte el a papírokat.",
                   "Iris aznap éjjel csillagászatórán volt a toronyban.",
                   "A házimanók sosem lépnek be engedély nélkül a tanáriba."]},
    4: {"cim": "A Tusa szabotőre", "intro": "Valaki tönkreteszi a Trimágus Tusa díszeit!",
        "gyanu": ["Ivan Dragov, egy durmstrangos", "Colette Ravel, egy beauxbatonsos", "Frics", "Edgar Plum, egy hetedéves"], "tettes": 1,
        "nyomok": ["Halványkék selyemszálak a feldúlt díszek között.",
                   "Egy francia nyelvű cetli: „Ce sera ma victoire!”",
                   "Ivan aznap éjjel végig a durmstrangos hajón volt.",
                   "Edgar pálcája eltört a héten – nem tudott varázsolni."]},
    5: {"cim": "A hamis rendeletek", "intro": "Hamis rendeletek jelennek meg a falakon Umbridge nevével!",
        "gyanu": ["Gregor Pike, egy inspektor", "Hóborc", "Selina Moss, egy mardekáros prefektus", "Benji Hart, egy hugrabugos"], "tettes": 2,
        "nyomok": ["A hamis rendeleteket zöld tintával írták.",
                   "Mindegyiken egy prefektusi pecsét nyoma látszik.",
                   "Hóborc nem tud szépen írni – csak firkálni.",
                   "Gregor aznap Londonban volt a Minisztériumban."]},
    6: {"cim": "Az eltűnő hozzávalók", "intro": "Ritka bájital-hozzávalók tűnnek el a szertárból!",
        "gyanu": ["Lumpsluck professzor", "Nora Finch, egy hollóhátas", "Frics", "Dobb, egy házimanó"], "tettes": 1,
        "nyomok": ["A polcon egy kék-bronz tollat találtak.",
                   "A tettes pontosan tudta, melyik hozzávaló mihez kell – nagyon okos diák lehet.",
                   "Lumpsluck aznap éjjel partit tartott – mindenki látta.",
                   "Frics fél a bájitaloktól, soha nem nyúl hozzájuk."]},
    7: {"cim": "Az áruló", "intro": "Valaki elárulja a rejtőzködő diákokat a Carrow-testvéreknek!",
        "gyanu": ["Owen Pratt, egy griffendéles", "Dorian Vex, egy mardekáros", "Mia Lark, egy hugrabugos", "Theo Quill, egy hollóhátas"], "tettes": 3,
        "nyomok": ["A Carrow-knak írt leveleket kék tintával írták.",
                   "Az áruló mindig a könyvtár felé tűnik el.",
                   "Dorian maga is a rejtekhelyen bujkált – őt is majdnem elkapták.",
                   "Mia és Owen aznap együtt voltak büntetőmunkán."]},
}

# --- titkos ellenség ---
ELLENSEG = "Corvin Hale"
ELLENSEG_KOR = 11

# --- visszatérő döntések: jel → (hány kör múlva, esemény) ---
JEL_ESEM = {
    "elsos": (40, E("j_elsos", "tan", "Az a diák, akinek évekkel ezelőtt megkerested a varangyát, ma prefektus – "
                                      "és kimenekít egy büntetőmunkából!", [
        ("Megköszönöm neki", {"boldog": 6, "hirnev": 3}), ("Barátságot kötök vele", {"kapcs": 10, "boldog": 4})])),
    "neville": (30, E("j_neville", "tan", "Neville, akinek régen segítettél takarítani, megment egy dühös ördöghuroktól!", [
        ("Hálásan megölelem", {"egeszseg": 8, "@Neville Longbottom": 10})])),
    "manok": (20, E("j_manok", "tan", "A házimanók nem felejtették el a segítségedet: titokban megjavítják minden "
                                      "holmidat, és süteményt hagynak az ágyadon.", [
        ("Köszönőlevelet hagyok nekik", {"boldog": 8, "egeszseg": 4, "hely": "konyha"})])),
    "bosszu": (15, E("j_bosszu", "tan", "Az idősebb diák, akit egyszer megtréfáltál, bosszút áll: kékre festi a hajadat!", [
        ("Dühöngök", {"boldog": -4, "hirnev": -2}), ("Nevetek rajta – jól áll!", {"boldog": 2, "hirnev": 4})])),
    "konyv": (25, E("j_konyv", "tan", "A párnád alá rejtett titokzatos könyv éjjel suttogni kezd… és megtanít egy ősi varázslatra!", [
        ("Hallgatom", {"varazs": 8, "vp": 3}), ("Elégetem – túl veszélyes", {"boldog": 2, "okos": 2})])),
}

# --- láncesemények: id → esemény ---
LANC = {
    "atjaro2": E("atjaro2", "tan", "Az átjáró mögött csigalépcső vezet le a sötétbe. Hideg szél fúj alulról.", [
        ("Lemegyek", {"lanc": "atjaro3", "varazs": 2}), ("Visszafordulok", {"okos": 1})]),
    "atjaro3": E("atjaro3", "tan", "A lépcső alján ősi terem rejtőzik. Egy régi varázsló portréja suttog a falon.", [
        ("Beszélek a portréval", {"esely": 60, "jo": {"okos": 6, "vp": 3}, "rossz": {"boldog": -3}}),
        ("Átkutatom a termet", {"g": 4, "varazs": 3})]),
    "unik2": E("unik2", "tan", "Ezüstös vért találsz a fűben… valami megsebzett egy unikornist.", [
        ("Követem a nyomot", {"lanc": "unik3", "egeszseg": -2}), ("Szólok Hagridnak", {"hirnev": 4, "hp": 10})]),
    "unik3": E("unik3", "tan", "Egy csuklyás alak hajol egy unikornis fölé! Észrevesz téged…", [
        ("Fényt villantok, és elfutok", {"varazs": 4, "hirnev": 5, "hp": 10}, {"varazslat": "feny"}),
        ("Futás!", {"egeszseg": -5, "boldog": -4})]),
    "uzenet2": E("uzenet2", "tan", "A bagolyházban egy csomag vár, rajta a neved, különös írással.", [
        ("Kibontom", {"esely": 70, "jo": {"g": 5, "boldog": 4}, "rossz": {"egeszseg": -4}}),
        ("Odaadom egy tanárnak", {"hirnev": 3, "hp": 10})]),
    "fluffy2": E("fluffy2", "tan", "Egy háromfejű kutya alszik az ajtó mögött – egy csapóajtón fekszik!", [
        ("Dúdolva próbálom altatni", {"esely": 50, "jo": {"varazs": 5, "okos": 4}, "rossz": {"egeszseg": -8}}),
        ("Lassan kihátrálok", {"okos": 2})]),
}

# --- ritka, nagy események (2%) ---
RITKA = [
    E("r_sarkany", "tan", "✦ RITKA ESEMÉNY ✦  Egy kis sárkány szabadult el a kastélyban!", [
        ("Megpróbálom megszelídíteni", {"esely": 40, "jo": {"hirnev": 15, "varazs": 8, "hp": 30}, "rossz": {"egeszseg": -15}}),
        ("Riasztom a tanárokat", {"hirnev": 5, "hp": 10})]),
    E("r_ido", "tan", "✦ RITKA ESEMÉNY ✦  Egy elejtett időnyerő megpördül a kezedben… egy nappal korábban ébredsz!", [
        ("Kihasználom a plusz napot", {"okos": 6, "varazs": 4, "vp": 3})]),
    E("r_baro", "tan", "✦ RITKA ESEMÉNY ✦  A Véres Báró megáll előtted, és súg egy titkot a kastélyról.", [
        ("Meghallgatom", {"okos": 5, "varazs": 5, "hely": "szukseg"})]),
    E("r_kincs", "tan", "✦ RITKA ESEMÉNY ✦  A tó vize egy régi, aranyveretes ládikát sodor a partra.", [
        ("Kinyitom", {"esely": 60, "jo": {"g": 20}, "rossz": {"egeszseg": -5, "g": 2}})]),
    E("r_fonix", "tan", "✦ RITKA ESEMÉNY ✦  Egy főnix száll a válladra, és gyógyító könnyet ejt a karcolásodra.", [
        ("Megsimogatom", {"egeszseg": 20, "boldog": 10})]),
    E("r_igazgato", "tan", "✦ RITKA ESEMÉNY ✦  Az igazgató behív az irodájába: „Úgy hallottam, különleges tehetség vagy…”", [
        ("Szerényen bólintok", {"vp": 5, "hirnev": 8}), ("Megkérdezem, mit tanulhatnék még", {"vp": 3, "okos": 6, "varazs": 4})]),
]

# --- élő barátok: két baráttal ---
KET_BARAT_T = [
    ("{a} és {b} összevesztek. Mindketten tőled várják, kinek az oldalára állsz.", [
        ("{a} oldalára állok", {"@a": 8, "@b": -8}), ("{b} oldalára állok", {"@a": -8, "@b": 8}),
        ("Kibékítem őket", {"esely": 50, "jo": {"@a": 5, "@b": 5, "boldog": 3}, "rossz": {"@a": -3, "@b": -3}})]),
    ("{a} születésnapja van! {b} meglepetésbulit szervez neki.", [
        ("Segítek szervezni (1 G)", {"g": -1, "@a": 10, "@b": 6, "boldog": 4}), ("Csak beköszönök", {"@a": 2})]),
]

# --- év végi vizsga: kvízkérdések (kérdés, [jó, rossz, rossz, rossz]) ---
KVIZ = [
    ("Melyik varázsige lebegteti a tárgyakat?", ["Wingardium Leviosa", "Lumos", "Alohomora", "Reparo"]),
    ("Mire jó az Alohomora?", ["Zárak kinyitására", "Fénygyújtásra", "Tárgyak javítására", "Lebegtetésre"]),
    ("Mi ellen véd a Patrónus bűbáj?", ["Dementorok ellen", "Trollok ellen", "Sárkányok ellen", "Kentaurok ellen"]),
    ("Melyik lény ellen jó a Riddikulusz?", ["Mumus", "Dementor", "Troll", "Kobold"]),
    ("Hány labda van egy kviddicsmeccsen?", ["4", "3", "2", "5"]),
    ("Hány pontot ér a cikesz elkapása?", ["150", "10", "50", "100"]),
    ("Mi a bezoár?", ["Kő, ami a legtöbb méreg ellen véd", "Egy bűbáj", "Egy kviddicsszabály", "Egy seprűfajta"]),
    ("Melyik növény sikolya ájulást okoz?", ["Mandragóra", "Ördöghurok", "Csalán", "Ibolya"]),
    ("Melyik varázsige gyújt fényt a pálca hegyén?", ["Lumos", "Nox", "Invito", "Stupor"]),
    ("Mit csinál a Nox?", ["Kioltja a pálca fényét", "Elaltat", "Kinyit egy ajtót", "Eltüntet"]),
    ("Mi az Expelliarmus hatása?", ["Kiüti az ellenfél pálcáját", "Felgyújt", "Lebegtet", "Megjavít"]),
    ("Melyik lény előtt kell meghajolni, mielőtt közelítesz?", ["Hippogriff", "Kentaur", "Házimanó", "Troll"]),
    ("Mi a Felix Felicis?", ["A szerencse főzete", "Igazságszérum", "Altatófőzet", "Hajnövesztő"]),
    ("Mire jó a Százfűlé-főzet?", ["Más ember alakját veszed fel", "Repülni tudsz", "Láthatatlan leszel", "Okosabb leszel"]),
    ("Mit jelent a K betű a bizonyítványban?", ["Kiváló", "Kevés", "Közepes", "Korrekt"]),
    ("Ki a Griffendél ház szelleme?", ["Félig Fej Nélküli Nick", "A Véres Báró", "A Szürke Hölgy", "A Pufók Fráter"]),
    ("Melyik ház szelleme a Véres Báró?", ["Mardekár", "Griffendél", "Hollóhát", "Hugrabug"]),
    ("Melyik ház címerállata a borz?", ["Hugrabug", "Hollóhát", "Mardekár", "Griffendél"]),
    ("Melyik ház címerállata a kígyó?", ["Mardekár", "Hugrabug", "Griffendél", "Hollóhát"]),
    ("Mire jó az Invito (Accio) bűbáj?", ["Magadhoz hívja a tárgyakat", "Eltolja a tárgyakat", "Kettévág", "Elrejt"]),
    ("Hány játékos van egy kviddicscsapatban?", ["7", "5", "9", "11"]),
    ("Kik láthatják a thesztrálokat?", ["Akik már láttak valakit meghalni", "Csak a tanárok", "Csak éjjel bárki",
                                         "Csak a hollóhátasok"]),
    ("Mit csinál a Reparo?", ["Megjavítja a törött tárgyakat", "Eltöri a tárgyakat", "Fényt gyújt", "Elaltat"]),
    ("Hogy hívják a Roxfort gondnokát?", ["Frics", "Hagrid", "Hóborc", "Binns"]),
    ("Ki tanítja a mágiatörténetet?", ["Binns professzor", "Flitwick professzor", "Bimba professzor", "Piton professzor"]),
    ("Mi a Roxfort kopogószellemének neve?", ["Hóborc", "Nick", "Frics", "Dobby"]),
    ("Hányadik évben írják a diákok az RBF-vizsgát?", ["5.", "3.", "7.", "6."]),
    ("Hányadik évben írják a RAVASZ-vizsgát?", ["7.", "5.", "4.", "6."]),
    ("Mi a kvaff?", ["A piros labda, amivel gólt dobnak", "A kis arany labda", "A vad, ütő labda", "Egy seprűfajta"]),
    ("Melyik varázsige kábítja el az ellenfelet?", ["Stupor", "Lumos", "Reparo", "Sonorus"]),
    ("Melyik bűbáj hangosítja fel a hangodat?", ["Sonorus", "Muffliato", "Nox", "Alohomora"]),
    ("Hol lakik Hagrid?", ["Egy kunyhóban a Rengeteg szélén", "A Hollóhát-toronyban", "A pincében", "Roxmortsban"]),
]

# --- bájitalok: (név, év, hozzávalók sorrendben) ---
BAJITALOK = [
    ("Kelésirtó főzet", 1, ["Szárított csalán", "Zúzott kígyófog", "Szarvas csiga", "Sültüske"]),
    ("Felejtés-főzet", 2, ["Léthé-víz", "Fagyöngy", "Valeriána-ág", "Szárított csalán"]),
    ("Zsugorító főzet", 3, ["Hernyó", "Százlábú", "Fügelé", "Patkánylép", "Pióca"]),
    ("Ébresztő főzet", 4, ["Szárított csalán", "Bezoár", "Fagyöngy", "Unikornisszőr"]),
    ("Erősítő főzet", 5, ["Griffkarom", "Sárkányvér", "Szarvas csiga", "Valeriána-ág", "Holdkő"]),
    ("Élő halál eszenciája", 6, ["Aszfodélosz-por", "Ürömgyökér", "Bódítóbab", "Valeriána-ág", "Lajhár-agy"]),
    ("Felix Felicis", 7, ["Hamvasbárány-tojás", "Tengeri hagyma", "Tormagyökér", "Unikornisszőr", "Holdkő"]),
]
HOZZAVALOK = sorted({h for _, _, l in BAJITALOK for h in l})

# --- befejezések ---
BEFEJEZESEK = {
    "auror": ("Auror", "A Minisztérium legjobb sötétvarázsló-vadásza lettél. Párbajaidról legendák szólnak."),
    "bajitalmester": ("Bájitalmester", "Saját bájitalboltot nyitsz az Abszol úton – a főzeteidért sorban állnak."),
    "tanar": ("Roxforti professzor", "Pár év múlva visszatérsz a Roxfortba – most már tanárként."),
    "kviddics": ("Kviddicsprofi", "Egy válogatott csapat igazol le. Csokibéka-kártya is készül rólad!"),
    "iro": ("Híres író", "A könyveid minden varázslóotthon polcán ott vannak."),
    "miniszter": ("Mágiaügyi tisztviselő", "A Minisztériumban gyorsan emelkedsz – egyszer talán miniszter leszel."),
    "gyogyito": ("Gyógyító a Szent Mungóban", "Ezreket gyógyítasz meg a Szent Mungó Ispotályban."),
    "sotet": ("Sötét varázsló", "A sötét hatalom útját választottad… az emberek suttogva mondják ki a neved."),
}


def kozos_fa_100():
    """A közös fa: 4 ág × 25 sor = 100 fókusz."""
    agak = [
        ("okos", ["Jegyzetelés művészete", "Könyvtári bérlet", "Tanulócsoport", "Gyorsolvasás", "Okos kérdések",
                  "IDŐNYERŐ (+1 akció/kör)", "Éjszakai tanulás", "Bájitaltan-jegyzetek", "Átváltoztatás-gyakorló",
                  "Csillagtérképek", "Rúnafejtés", "Számmisztika", "Mugliismeret", "RBF-felkészítő", "Vizsgamester",
                  "Tudós barátok", "Kutatónapló", "Tudományos dolgozat", "A könyvtáros segédje", "Ősi könyvek",
                  "Professzori ajánlás", "RAVASZ-felkészítő", "Egyetemi szint", "RAVASZ-mester", "A Roxfort legokosabbja"]),
        ("varazs", ["Pálcaforgatás", "Gyakorlóterem", "Párbajtréning", "Pontos célzás", "Gyors pálca", "A Szükség Szobája",
                    "Pajzsmester", "Néma gyakorlás", "Bűbájvirtuóz", "Átváltoztató kéz", "Rontások ismerete",
                    "Patrónus-edzés", "Ellenátkok", "Elmepajzs", "Párbajbajnok", "Hoppanálás-tanfolyam", "Erős varázsmag",
                    "Pálcamester tanítványa", "Ősi mágia", "Az elemek ura", "A sötétség ellenfele", "Varázslómester",
                    "Pálca és lélek", "Nagy varázsló", "A kor legnagyobb varázslója"]),
        ("boldog", ["Kedves szomszéd", "NAPIREND (+1 akció/kör)", "Klubhelyiségi esték", "Közös reggelik", "Levelezőtársak",
                    "Roxmortsi hétvégék", "Házimanó-barátság", "Bulik szervezője", "Jó hallgatóság", "Mindenki ismer",
                    "Segítőkész kéz", "Csapatszellem", "MINDENRE VAN IDŐM (+1 akció)", "Barátság-karkötők", "Nyári levelek",
                    "Titkos társaság", "Bátorító szavak", "Hősies barát", "Híd a házak között", "Diákönkormányzat",
                    "Mentor a kicsiknek", "Szeretett diák", "Életre szóló kötelék", "Örök barátság", "Mindenki barátja"]),
        ("hirnev", ["Zsebpénz-terv", "Seprűnyél-tudás", "Kis vállalkozás", "Bagolyposta-futár", "Kviddics-sztár",
                    "Takarékosság", "Cikk a Reggeli Prófétában", "Saját szurkolótábor", "Befektetés a Gringottsban",
                    "Seprűbolt-partner", "Híres diák", "Interjú a Hírverőben", "Saját márka", "Üzleti tippek",
                    "Profi kviddics-ajánlat", "TITKÁR-BAGOLY (+1 akció)", "Gringotts-ösztöndíj", "Híres szerző",
                    "Minisztériumi kapcsolatok", "Varázsvilági hírnév", "Aranyérem", "Saját csokibéka-kártya",
                    "Nemzetközi hírnév", "Legenda a Roxfortban", "Örök dicsőség"]),
    ]
    tantargyak = ["Bűbájtan", "Átváltoztatástan", "Bájitaltan", "Csillagászat", "Mágiatörténet", "Gyógynövénytan"]
    fa = []
    for osz, (fo_stat, nevek) in enumerate(agak):
        for sor, nev in enumerate(nevek):
            t = sor // 4 + 1
            kor = min(8, 2 + sor // 4)
            if "akció" in nev:
                h = {"akcio": 1}
            elif fo_stat == "okos":
                h = {"okos": 2 + t * 2}
                if sor % 3 == 2:
                    h["j:" + tantargyak[sor % len(tantargyak)]] = 4 + t
            elif fo_stat == "varazs":
                h = {"varazs": 2 + t * 2}
                if sor % 4 == 3:
                    h["vp"] = t
            elif fo_stat == "boldog":
                h = {"boldog": 2 + t * 2, "kapcs": 3 + t}
            else:
                h = [{"g": 2 + t * 2}, {"hirnev": 2 + t * 2}, {"kv": 3 + t * 2}][sor % 3]
                if sor % 5 == 4:
                    h["hp"] = 10 * t
            i = osz * 25 + sor
            fa.append({"id": f"k{i}", "nev": nev, "kor": kor, "x": 10 + osz * 190, "y": 40 + sor * 105,
                       "elo": [f"k{i - 1}"] if sor else [], "hatas": h, "ar": FOKUSZ_AR[kor],
                       "ev": min(7, 1 + sor * 7 // 25)})
    return fa


KOZOS_FA = kozos_fa_100()
KOZOS_VER = 2

# régi eseményekhez jelek, házpontok, láncok, helyek
for _e in ESEMENYEK:
    _v = _e["v"]
    if _e["id"] == "varangy":
        _v[0][1]["jel"] = "elsos"
    elif _e["id"] == "neville":
        _v[0][1]["jel"] = "neville"
    elif _e["id"] == "manok":
        _v[1][1]["jel"] = "manok"
    elif _e["id"] == "talar":
        _v[2][1]["jel"] = "bosszu"
    elif _e["id"] == "konyv":
        _v[2][1]["jel"] = "konyv"
    elif _e["id"] == "atjaro":
        _v[0][1]["lanc"] = "atjaro2"
    elif _e["id"] == "unikornis":
        _v[0][1]["lanc"] = "unik2"
    elif _e["id"] == "titkosuzenet":
        _v[0][1]["jo"]["lanc"] = "uzenet2"
    elif _e["id"] == "harmadikemelet":
        _v[1][1]["jo"]["lanc"] = "fluffy2"
    elif _e["id"] == "korte":
        _v[0][1]["hely"] = "konyha"
    elif _e["id"] == "szukseg":
        _v[0][1]["hely"] = "szukseg"
    elif _e["id"] == "hazpont":
        _v[0][1]["hp"] = 10
        _v[1][1]["hp"] = 10
    elif _e["id"] == "pontlevonas":
        _v[0][1]["hp"] = -20
        _v[1][1]["jo"]["hp"] = 10
        _v[1][1]["rossz"]["hp"] = -30
    elif _e["id"] == "frics":
        _v[0][1]["hp"] = -10
        _v[1][1]["hp"] = -10
    elif _e["id"] == "legjobbjegy":
        _v[0][1]["hp"] = 10
ESEMENYEK.append(E("szellemszallas", "tan", "Roxmortsban azt suttogják, a Szellemszállásba egy titkos alagút vezet a Fúriafűz alól.", [
    ("Megkeresem az alagutat", {"esely": 50, "jo": {"hely": "szellemszallas", "boldog": 4}, "rossz": {"egeszseg": -6}}),
    ("Biztosan csak mese", {"okos": 1})], (3, 7)))
ESEMENYEK.append(E("kamrabejarat", "tan", "Egy elhagyott lánymosdóban kígyóra emlékeztető vésetet látsz egy csapon…", [
    ("Közelebbről megnézem", {"esely": 40, "jo": {"hely": "kamra", "varazs": 3}, "rossz": {"boldog": -3}}),
    ("Gyorsan kimegyek", {"okos": 1})], (2, 7)))
FIX[(4, 13)] = E("mennydorgo", "tan", "A Tusa első próbája: sárkányok! Az egyik egy dühös magyar mennydörgő – "
                                      "az ápolói magyarul kiabálnak egymásnak.", [
    ("Magyarul segítek a sárkányápolóknak", {"hirnev": 8, "varazs": 4, "hp": 20}, {"nyelv": ["Magyar", 50]}),
    ("Izgulva szurkolok", {"boldog": 4}),
    ("Közelebb lopózom", {"esely": 40, "jo": {"varazs": 5, "hirnev": 4}, "rossz": {"egeszseg": -8}})])
DIAKOK[ELLENSEG] = ("Mardekár", 1)


# ================= 7. KÖR: jobb párbaj, kviddics-taktikák, iskolaközi versenyek, órák =================
PB_ALLAPOT = {   # varázslat: (állapot, esély) – az eltalált ellenfél kihagy egy kört
    "Lefegyverzés": ("lefegyverezve", 0.4), "Kábítás": ("elkábult", 0.35), "Kötöző bűbáj": ("megkötözve", 0.35),
    "Levicorpus": ("fejjel lefelé lóg", 0.4), "Kocsonyaláb-rontás": ("kocsonyalábú", 0.35),
    "Botlasztó ártás": ("összeragadt a lába", 0.3), "Akadályozó ártás": ("lelassult", 0.35),
}

TAKTIKAK = {
    "Támadó": {"tam": 0.05, "vedp": 0.05, "leiras": "Sok gól nektek – de nekik is."},
    "Kiegyensúlyozott": {"tam": 0.025, "vedp": 0.022, "leiras": "Biztonságos, átlagos játék."},
    "Védekező": {"tam": 0.0, "vedp": -0.01, "leiras": "Kevés gól mindkét oldalon."},
    "Karvalyfej támadó alakzat": {"tam": 0.075, "vedp": 0.03, "leiras": "Nyílhegy-alakzat: a hajtók egy csúcsba rendeződve törnek előre."},
    "Porszkov-csel": {"tam": 0.06, "vedp": 0.015, "leiras": "A kvaffal felfelé húzol, lent a társad várja a passzt."},
    "Plumpton-passz": {"tam": 0.045, "vedp": 0.02, "cik_sajat": 1.25, "leiras": "Fogó-trükk: közben a cikeszre is jobban figyeltek."},
    "Fordított passz": {"tam": 0.07, "vedp": 0.02, "faul": 0.12, "leiras": "Hátrafelé passz – gyors, de néha szabálytalannak ítélik."},
    "Vronszkij-műbukás": {"tam": 0.02, "vedp": 0.02, "cik_ellen": 0.35, "cik_sajat": 1.4, "serules": 0.12,
                          "leiras": "A fogó zuhanórepülése: az ellenfél fogója a földbe csapódhat! (Kicsit veszélyes.)"},
    "Dupla terelős védelem": {"tam": 0.01, "vedp": 0.0, "vedx": 0.6, "leiras": "Két terelő együtt üti a gurkót – erős védelem."},
    "Parkin-harapófogó": {"tam": 0.03, "vedp": 0.01, "vedx": 0.7, "leiras": "Három játékos fogja közre az ellenfél hajtóját."},
    "Tengeri csillag és bot": {"tam": 0.0, "vedp": 0.0, "vedx": 0.45, "leiras": "Őrző-védelem: egy kézzel, egy lábbal a seprűn."},
}
ALAP_TAKTIKAK = ["Támadó", "Kiegyensúlyozott", "Védekező"]
BOLT_ID["kviddicskonyv"]["taktika"] = ["Karvalyfej támadó alakzat", "Porszkov-csel"]
BOLT_ID["kviddicskonyv"]["leiras"] = "Szabályok és 2 taktika: Karvalyfej, Porszkov-csel."
for _t in ({"id": "taktika2", "nev": "Kviddics-taktikák nagykönyve", "ar": 4, "hely": 1, "hatas": {"kv": 3},
            "taktika": ["Plumpton-passz", "Dupla terelős védelem", "Parkin-harapófogó"],
            "leiras": "3 új taktika: Plumpton-passz, Dupla terelős védelem, Parkin-harapófogó."},
           {"id": "taktika3", "nev": "A fogók titkai", "ar": 6, "hely": 1, "min_ev": 2, "hatas": {"kv": 4},
            "taktika": ["Vronszkij-műbukás", "Tengeri csillag és bot", "Fordított passz"],
            "leiras": "3 haladó taktika, köztük a híres Vronszkij-műbukás! 2. évtől."}):
    BOLT.append(_t)
    BOLT_ID[_t["id"]] = _t

ISKOLAK = {"Beauxbatons": "#3a6ea5", "Durmstrang": "#5b4a3a", "Ilvermorny": "#2a5a7a", "Mahoutokoro": "#c06080",
           "Castelobruxo": "#2f7a2f", "Uagadou": "#b07a20"}
ISKOLAKOZI_KOR = 9
EREMEK.append(("nemzetkozi", "Nemzetközi bajnok", "Nyerj meg egy iskolaközi versenyt",
               lambda A: A["szamlalo"].get("iskolakozi", 0) >= 1))
EREMEK.append(("osztalyelso", "Az osztály legjobbja", "Légy első 5 órán",
               lambda A: A["szamlalo"].get("ora_elso", 0) >= 5))

# --- órák minijátékai ---
ORA_KERDES = {
    "Átváltoztatástan": [
        ("Egy gyufát kell tűvé változtatnod. Mire figyelsz a legjobban?",
         ["Pontos pálcamozdulatra és erős elképzelésre", "Minél hangosabb kiabálásra", "Hogy minél gyorsabban kész legyen"]),
        ("A teknősbékád félig teáscsésze lett. Mit csinálsz?",
         ["Visszaváltoztatom, és lassabban újrakezdem", "Megiszom belőle a teát", "Elrejtem a pad alá"]),
        ("McGalagony professzor az óra elején macskává változik. Mi ez?",
         ["Animágia – a varázsló állattá tud válni", "Egy átok, ami rajta ragadt", "Csak egy kóbor macska"]),
        ("Egérből tubákos szelencét csinálsz, de még szőrös. Mi hiányzott?",
         ["Több koncentráció a végén", "Több szőr", "Hangosabb varázsige"]),
        ("Mi történik, ha félbehagysz egy átváltoztatást?",
         ["A tárgy félig átalakult állapotban marad", "Magától befejeződik", "Felrobban a terem"])],
    "Sötét varázslatok kivédése": [
        ("Egy mumus a legnagyobb félelmed alakját veszi fel. Mivel győzöd le?",
         ["Nevetéssel – Riddikulusz!", "Elfutással", "Kiabálással"]),
        ("Közeledik egy dementor. Mire gondolsz a Patrónushoz?",
         ["A legboldogabb emlékemre", "A házi feladatra", "A dementor arcára"]),
        ("Egy vörössipkás les rád a híd alatt. Mit tudsz róla?",
         ["Veszélyes kis lény – messziről elkerülöm", "Barátságos, mindenkit megölel", "Csak éjjel virágzik"]),
        ("Valaki átkot szór rád. Mi a legjobb első lépés?",
         ["Pajzsbűbáj (Protego)", "Becsukom a szemem", "Visszakiabálok"]),
        ("Egy lidércfény befelé csalogat a mocsárba. Mit teszel?",
         ["Nem követem a fényt", "Követem, biztos kincs van ott", "Megpróbálom megfogni"])],
    "Gyógynövénytan": [
        ("Az ördöghurok a lábad köré tekeredik! Mit teszel?",
         ["Fényt és meleget varázsolok – azt utálja", "Rángatózom, hogy kiszabaduljak", "Vizet öntök rá"]),
        ("Mandragórát ültetsz át. Mi a legfontosabb?", ["Fülvédő – a sikolya elájít", "Kesztyű nélkül dolgozni", "Énekelni neki"]),
        ("Egy harapós növény csattog feléd. Hogyan közelítesz?",
         ["Sárkánybőr kesztyűben, óvatosan", "Puszit adok neki", "Puszta kézzel megsimogatom"]),
        ("Mi kell a legtöbb varázsnövénynek?", ["Megfelelő fény, víz és türelem", "Minél több cukor", "Kiabálás"]),
        ("A növényed levelei sárgák és szárazak. Mi lehet a baj?", ["Kevés vizet kapott", "Túl boldog", "Túl sok bűbájt hallott"])],
    "Mágiatörténet": [
        ("Hány alapítója volt a Roxfortnak?", ["Négy", "Kettő", "Hét"]),
        ("Melyik NEM a Roxfort alapítója?", ["Merlin", "Godric Griffendél", "Helga Hugrabug"]),
        ("Miért rejtik el a varázslók a világukat a muglik elől?",
         ["A titoktartási törvény miatt, hogy ne legyen baj", "Mert unalmasnak tartják a muglikat", "Mert a muglik nem tudnak olvasni"]),
        ("Kik lázadtak sokszor a varázslótörténelemben (Binns professzor kedvenc témája)?", ["A koboldok", "A muglik", "A sárkányok"]),
        ("Mi a Roxfort jelmondata?", ["Draco dormiens nunquam titillandus", "Carpe diem", "Veni, vidi, vici"])],
    "Repülés": [
        ("Erős szél fúj balról. Mit teszel?", ["Kicsit balra dőlök, hogy ellensúlyozzam", "Elengedem a seprűt", "Jobbra dőlök"]),
        ("Túl gyorsan zuhansz! Hogyan állsz meg?", ["Felhúzom a seprű nyelét", "Lefelé nyomom", "Leugrom"]),
        ("Hogyan szállsz fel helyesen?", ["Elrugaszkodom a földtől", "Várok, hogy magától felemeljen", "Fordítva ülök rá"]),
        ("Leszállás előtt mit teszel?", ["Lassítok, és leengedem a seprűt", "Gyorsítok", "Hátrafordulok"])],
    "Legendás lények gondozása": [
        ("Egy hippogriffhez közelítesz. Mit teszel először?",
         ["Meghajolok, és megvárom, míg visszahajol", "Megsimogatom a csőrét", "Hátulról közelítek"]),
        ("Egy kis fekete, kacsacsőrű lény kotorászik a zsebedben. Mit akar?",
         ["Csillogó, fényes tárgyakat gyűjt", "Füvet eszik", "Aludni akar"]),
        ("Hogyan bánsz egy pálcafa-őrrel?", ["Rovarral kínálom, és óvatos vagyok", "Erővel leveszem a fáról", "Rákiabálok"]),
        ("Egy unikornis közelében mire vigyázol?", ["Lassan, nyugodtan közelítek – nagyon félénk", "Rohanok felé", "Meg akarom lovagolni"])],
}
BOLYGOK = ["Merkúr", "Vénusz", "Föld", "Mars", "Jupiter", "Szaturnusz"]
PALCA_MOZDULAT = ["⬆", "⬇", "⬅", "➡", "↻"]
ORA_STAT = {"Átváltoztatástan": "okos", "Bűbájtan": "varazs", "Bájitaltan": "okos", "Sötét varázslatok kivédése": "varazs",
            "Gyógynövénytan": "okos", "Csillagászat": "okos", "Mágiatörténet": "okos", "Repülés": "egeszseg",
            "Legendás lények gondozása": "boldog"}


# ================= 8. KÖR: kihívások, bossok, háziállatok, rajtaütés =================
KIHIVASOK = [
    ("tanul2", "Tanulj kétszer (Bizonyítvány fül)", "tanul", 2),
    ("munka1", "Dolgozz egyszer (Tevékenység fül)", "munka", 1),
    ("barat1", "Tölts időt egy baráttal (Kapcsolatok fül)", "egyutt", 1),
    ("parbaj1", "Nyerj egy párbajt (Varázslatok fül → gyakorló párbaj)", "parbaj", 1),
    ("kaland1", "Menj el egy kalandra (Tevékenység fül → Kalandok)", "kaland", 1),
    ("nyelv1", "Tanulj nyelvet (Tevékenység fül)", "nyelv", 1),
    ("ora3", "Légy top 3-ban a mai órán", "ora_top3", 1),
    ("edzes1", "Eddz a kviddicscsapattal (Kviddics fül)", "edzes", 1),
    ("hp20", "Szerezz 20 házpontot", "hp", 20),
    ("allat1", "Játssz a háziállatoddal (Abszol út fül → szobarész)", "allat", 1),
]
BOSS_KOR = 12
BOSSOK = {   # év: (név, szín, életerő, lépések, leírás)
    1: ("Hegyi troll", "#6b7a4a", 100, [("Bunkócsapás", "tamad", 16, 0), ("Ordítás", "trukk", 9, 0),
                                       ("Rúgás", "tamad", 12, 0), ("Ostobán megtorpan", "pajzs", 0, 0)],
        "Egy hatalmas hegyi troll tört be a pincébe, és a Nagyterem felé tart!"),
    2: ("Óriáskígyó a pincében", "#2f5a2a", 120, [("Méregharapás", "tamad", 20, 0), ("Dermesztő pillantás", "trukk", 14, 0),
                                                 ("Tekeredés", "trukk", 12, 0), ("Pikkelypáncél", "pajzs", 0, 0)],
        "A pince mélyéről egy gigantikus kígyó kúszik elő!"),
    3: ("Dementorraj", "#2a2a3a", 135, [("Lélekszívás", "tamad", 20, 0), ("Jeges hideg", "trukk", 14, 0), ("Sötét köd", "kiter", 0, 0)],
        "Dementorok lepik el a kviddicspályát! Minden boldogság elfogy körülötted…"),
    4: ("Elszabadult sárkány", "#8b2a1a", 160, [("Tűzokádás", "tamad", 26, 0), ("Farokcsapás", "trukk", 15, 0),
                                               ("Szárnycsapás", "tamad", 17, 0), ("Páncélos pikkely", "pajzs", 0, 0)],
        "A Tusa egyik sárkánya elszabadult, és a kastély felé repül!"),
    5: ("Óriás akromantula", "#3a2a1a", 175, [("Fullánk", "tamad", 24, 0), ("Pókháló", "trukk", 17, 0),
                                             ("Csáprágó", "tamad", 19, 0), ("Hátrál", "kiter", 0, 0)],
        "Egy óriási akromantula mászott elő a Tiltott Rengetegből!"),
    6: ("Inferusok serege", "#cfd8d0", 190, [("Hideg kezek", "tamad", 22, 0), ("Lerántás a tóba", "trukk", 19, 0),
                                            ("Tömeges roham", "tamad", 28, 0)],
        "Élőhalott inferusok emelkednek ki a tóból!"),
    7: ("Halálfaló-osztag", "#1a1a1a", 210, [("Kábító átok", "tamad", 26, 0), ("Lefegyverzés", "trukk", 15, 0),
                                            ("Robbantó átok", "tamad", 30, 0), ("Protego", "pajzs", 0, 0)],
        "Halálfalók törtek be a kastélyba!"),
}
RAJTA_LEPESEK = [("Hármas átok", "tamad", 17, 0), ("Gáncsolás", "trukk", 11, 0), ("Közös pajzs", "pajzs", 0, 0),
                 ("Lefegyverzés", "trukk", 12, 0)]
ALLAT_NEVEK = {"macska": ["Cirmi", "Mirci", "Bajusz", "Pamacs"], "bagoly": ["Huhu", "Tollas", "Szürkeszárny"],
               "varangy": ["Brekus", "Trevor II.", "Varancs"], "fonix": ["Lángtoll", "Parázs", "Hamvas"]}
EREMEK.append(("kihivas10", "Kihívásvadász", "Teljesíts 10 napi kihívást", lambda A: A["szamlalo"].get("kihivas", 0) >= 10))
EREMEK.append(("boss3", "Szörnyvadász", "Győzz le 3 főellenséget", lambda A: A["szamlalo"].get("boss", 0) >= 3))
EREMEK.append(("allat5", "Állatbarát", "Legyen egy 5. szintű háziállatod",
               lambda A: any(allat_szint_xp(x) >= 5 for x in A.get("allat_xp", {}).values())))


def allat_szint_xp(xp):
    """Háziállat szintje: egyre több XP kell (max 10. szint)."""
    return min(10, 1 + int((xp / 6) ** 0.5))


# ================= 9. KÖR: választható tantárgyak, 3 játék óránként =================
VALASZTHATO = {
    "Legendás lények gondozása": ("Hagrid", "Hippogriffek, nifflerek és még ezer csodás lény."),
    "Rúnaismeret": ("Babbling professzor", "Ősi írásjelek megfejtése – csendes, okos tantárgy."),
    "Számmisztika": ("Vector professzor", "A számok varázsereje. Hermione kedvence!"),
    "Jóslástan": ("Trelawney professzor", "Kristálygömb, teafű, csillagjóslás… a köd mögött."),
    "Mugliismeret": ("Burbage professzor", "Hogyan élnek a muglik? Telefon, autó, gumikacsa!"),
}
ORA_KERDES.update({
    "Bűbájtan": [
        ("Melyik varázsige lebegteti a tárgyakat?", ["Wingardium Leviosa", "Lumos", "Nox"]),
        ("Hogyan kell helyesen mondani?", ["Levi-ÓÓ-sza", "Levio-SZÁÁ", "Bárhogy, mindegy"]),
        ("Mit csinál a Lumos?", ["Fényt gyújt a pálca hegyén", "Kinyit egy ajtót", "Eltüntet valamit"]),
        ("Melyik bűbáj javít meg törött dolgokat?", ["Reparo", "Invito", "Stupor"]),
        ("Mi a legfontosabb egy bűbájnál?", ["Pontos mozdulat és kiejtés", "Minél nagyobb pálca", "Hangos kiabálás"])],
    "Bájitaltan": [
        ("Mi a bezoár?", ["Kő, ami a legtöbb méreg ellen véd", "Egy gyógynövény", "Egy üstfajta"]),
        ("Zöld füst száll az üstből, pedig kéknek kéne. Mit teszel?",
         ["Leveszem a tűzről, és megnézem a receptet", "Még több hozzávalót dobok bele", "Megkóstolom"]),
        ("Mire jó a Százfűlé-főzet?", ["Más alakját veszed fel", "Repülni tudsz", "Okosabb leszel"]),
        ("Miért kell pontosan úgy kevergetni, ahogy a recept írja?",
         ["Mert különben elrontod a főzetet", "Mert úgy gyorsabb", "Teljesen mindegy"])],
    "Csillagászat": [
        ("Melyik bolygó van legközelebb a Naphoz?", ["Merkúr", "Mars", "Jupiter"]),
        ("Melyik a legnagyobb bolygó?", ["Jupiter", "Föld", "Mars"]),
        ("Melyik a „vörös bolygó”?", ["Mars", "Vénusz", "Szaturnusz"]),
        ("Melyik bolygónak vannak látványos gyűrűi?", ["Szaturnusz", "Merkúr", "Mars"]),
        ("Mit figyeltek távcsővel csillagászatórán?", ["Csillagokat és bolygókat", "Kviddicsmeccset", "A tó halait"])],
    "Rúnaismeret": [
        ("Mit fejtenek meg a rúnaismeret-órán?", ["Ősi írásjeleket", "Bájitalrecepteket", "Kviddicsszabályokat"]),
        ("Egy rúnasor: ᚱᚢᚾᚨ. Hány jelből áll?", ["4", "3", "5"]),
        ("Ha a ᚠ jel „gazdagságot” jelent, mit jelenthet a ᚠᚠ?", ["Nagy gazdagság", "Szegénység", "Eső"]),
        ("Mivel fejted meg legkönnyebben a rúnákat?", ["Rúnaszótárral és türelemmel", "Találgatással", "Pálcalengetéssel"])],
    "Számmisztika": [
        ("Mi a következő szám: 2, 4, 8, 16, …?", ["32", "20", "24"]),
        ("Mi a következő szám: 1, 3, 5, 7, …?", ["9", "8", "11"]),
        ("Mi a következő szám: 1, 1, 2, 3, 5, …?", ["8", "6", "7"]),
        ("Mennyi 3 × 7? (A 7 a legvarázslatosabb szám!)", ["21", "24", "18"]),
        ("Hány év a roxforti tanulmány?", ["7", "5", "6"])],
    "Jóslástan": [
        ("Mit használ Trelawney professzor a jósláshoz?", ["Kristálygömböt és teafüvet", "Kviddicslabdát", "Szótárt"]),
        ("Mit lát a legtöbb diák a kristálygömbben?", ["Csak ködöt", "A jövőt kristálytisztán", "A saját arcát"]),
        ("Hol van a jóslástanterem?", ["Az Északi torony tetején", "A pincében", "A konyhában"]),
        ("Trelawney azt jósolja, hogy veszély les rád. Mit teszel?",
         ["Mosolygok – mindig ezt mondja", "Egy hétre elbújok", "Sírva fakadok"])],
    "Mugliismeret": [
        ("Mire jó a telefon?", ["Messziről beszélni valakivel", "Főzni", "Repülni"]),
        ("Mi az a gumikacsa? (Arthur Weasley kedvenc kérdése)", ["Fürdőjáték", "Egy madárfajta", "Egy autó"]),
        ("Mivel utaznak a muglik seprű helyett?", ["Autóval, busszal, vonattal", "Repülő szőnyeggel", "Hop-porral"]),
        ("Mi a villanykörte?", ["Lámpa, ami árammal világít", "Gyümölcs", "Egy varázspálca"])],
})
# minden tantárgynak 3 játéka: (típus, cím, extra)
ORA_JATEKOK = {
    "Bűbájtan": [("celzas", "Lebegtetés: tartsd a tollat pont a zöld sávban!", "🪶".replace("🪶", "✎")),
                 ("celpont", "Gyertyagyújtás: lobbantsd lángra a felvillanó gyertyákat!", ("gyertyákra", "arany")),
                 ("kerdes", "Bűbájkvíz", None)],
    "Átváltoztatástan": [("celzas", "Állítsd be a varázserőt: ne túl sok, ne túl kevés!", "⚡"),
                         ("kockazat", "Teknősből teáskanna – lépésről lépésre!", ["Páncél", "Fej", "Lábak", "Fül", "Csőr", "Fényezés"]),
                         ("kerdes", "Átváltoztatás-kvíz", None)],
    "Bájitaltan": [("kockazat", "Kockázatos főzés: minden hozzávaló javít a főzeten… vagy felrobbantja!",
                    ["Csalán", "Kígyófog", "Bezoár", "Holdkő", "Sárkányvér", "Főnixtoll"]),
                   ("celzas", "Hőfok-szabályozás: vedd le a tűzről pont jókor!", "♨"),
                   ("kerdes", "Bájitalkvíz", None)],
    "Sötét varázslatok kivédése": [("celpont", "Csintalan tündérek szabadultak el – kábítsd el őket!", ("tündérekre", "lila")),
                                   ("celzas", "Pajzs-időzítés: emeld fel a Protegót a megfelelő pillanatban!", "🛡".replace("🛡", "◈")),
                                   ("kerdes", "SVK-kvíz", None)],
    "Gyógynövénytan": [("kockazat", "Mandragóra-átültetés: minél többet ültetsz át, annál jobb… ha nem sikolt fel!",
                        ["1. növény", "2. növény", "3. növény", "4. növény", "5. növény", "6. növény"]),
                       ("celpont", "Kártevők! Szedd le a csigákat a varázsnövényekről!", ("csigákra", "zold")),
                       ("kerdes", "Gyógynövénykvíz", None)],
    "Csillagászat": [("celzas", "Távcső-élesítés: állítsd be a fókuszt!", "✶"),
                     ("celpont", "Hullócsillag-vadászat: kattints a hullócsillagokra!", ("hullócsillagokra", "arany")),
                     ("kerdes", "Bolygókvíz", None)],
    "Mágiatörténet": [("kerdes", "Történelemkvíz", None),
                      ("kockazat", "Kincsvadászat a régi archívumban: nyiss ki még egy porlepte ládát?",
                       ["1. láda", "2. láda", "3. láda", "4. láda", "5. láda", "6. láda"]),
                      ("celpont", "Huzat! Kapd el a szálló jegyzetlapokat!", ("lapokra", "arany"))],
    "Repülés": [("celzas", "Egyensúlyozás a seprűn: tartsd középen!", "➶"),
                ("celpont", "Repülj át a felbukkanó karikákon!", ("karikákra", "arany")),
                ("kerdes", "Repüléskvíz", None)],
    "Legendás lények gondozása": [("kockazat", "Közelíts a hippogriffhez lépésről lépésre!",
                                   ["Meghajlás", "Egy lépés", "Még egy", "Kinyújtott kéz", "Simogatás", "Repülés rajta"]),
                                  ("celpont", "Egy niffler elszabadult – kapd el, ahol felbukkan!", ("nifflerekre", "arany")),
                                  ("kerdes", "Lénykvíz", None)],
    "Rúnaismeret": [("kerdes", "Rúnakvíz", None),
                    ("kockazat", "Ősi kőtábla megfejtése – merj még egy sort lefordítani?",
                     ["1. sor", "2. sor", "3. sor", "4. sor", "5. sor", "6. sor"]),
                    ("celzas", "Rúnavésés: vésd a jelet pont a helyére!", "ᚱ")],
    "Számmisztika": [("kerdes", "Számrejtvények", None),
                     ("kockazat", "Varázsképlet: adj hozzá még egy számot?", ["3", "7", "12", "21", "33", "77"]),
                     ("celpont", "Szerencseszámok repkednek – kapd el őket!", ("számokra", "lila"))],
    "Jóslástan": [("kockazat", "Kristálygömb: nézz bele mélyebben… ha mered!",
                   ["Köd", "Árnyak", "Egy alak", "Egy hely", "Egy dátum", "A JÖVŐ"]),
                  ("celzas", "Teafű-olvasás: fordítsd meg a csészét a megfelelő pillanatban!", "☕".replace("☕", "◯")),
                  ("kerdes", "Jóslástan-kvíz", None)],
    "Mugliismeret": [("kerdes", "Muglikvíz", None),
                     ("celpont", "Arthur Weasley elhagyta a dugóit – szedd össze őket!", ("dugókra", "piros")),
                     ("kockazat", "Mugli-szerkezet szétszedése: csavarj ki még egy csavart?",
                      ["1. csavar", "2. csavar", "3. csavar", "4. csavar", "5. csavar", "6. csavar"])],
}
ORA_STAT.update({"Rúnaismeret": "okos", "Számmisztika": "okos", "Jóslástan": "boldog", "Mugliismeret": "okos"})


def aktiv_targyak(ev, A=None):
    t = list(TARGYAK_ALAP)
    if ev == 1:
        t.append("Repülés")
    if ev >= 3:
        if A is not None and A.get("valaszthato"):
            t += A["valaszthato"]
        else:
            t.append("Legendás lények gondozása")
    if ev >= 6 and A is not None and A.get("ravasz"):
        t = list(A["ravasz"])
    return t


# ================= 10. KÖR: valószerűség – házak ellentéte, könyvbeli részletek =================
ELLENSEGES_HAZ = {"Griffendél": "Mardekár", "Mardekár": "Griffendél"}
IDOSEBB = {"Fred Weasley", "George Weasley", "Cedric Diggory", "Cho Chang"}      # nem osztálytársak
FIATALABB = {"Ginny Weasley", "Luna Lovegood"}
# közös órák (a könyvek szerint pl. a griffendélesek a mardekárosokkal járnak bájitaltanra)
KOZOS_ORA = {
    "Bájitaltan": {"Griffendél": "Mardekár", "Mardekár": "Griffendél", "Hollóhát": "Hugrabug", "Hugrabug": "Hollóhát"},
    "Repülés": {"Griffendél": "Mardekár", "Mardekár": "Griffendél", "Hollóhát": "Hugrabug", "Hugrabug": "Hollóhát"},
    "Legendás lények gondozása": {"Griffendél": "Mardekár", "Mardekár": "Griffendél", "Hollóhát": "Hugrabug",
                                  "Hugrabug": "Hollóhát"},
    "Gyógynövénytan": {"Griffendél": "Hugrabug", "Hugrabug": "Griffendél", "Mardekár": "Hollóhát", "Hollóhát": "Mardekár"},
    "Bűbájtan": {"Griffendél": "Hollóhát", "Hollóhát": "Griffendél", "Mardekár": "Hugrabug", "Hugrabug": "Mardekár"},
}
HAZ_TOBBES = {"Griffendél": "griffendélesekkel", "Mardekár": "mardekárosokkal", "Hollóhát": "hollóhátasokkal",
              "Hugrabug": "hugrabugosokkal"}
for _h, _plusz in (("Griffendél", {"Crak": -20, "Monstro": -20, "Pansy Parkinson": -15}),
                   ("Mardekár", {"Seamus Finnigan": -15, "Neville Longbottom": -10})):
    KEZDO_DIAK[_h].update(_plusz)

ESEMENYEK.extend([
    # --- Griffendél ↔ Mardekár ---
    E("g_malfoy", "tan", "Malfoy a folyosón, Crakkal és Monstróval: „Hé, griffendéles! Hallom, a házatok idén is "
                         "utolsó lesz a Házkupában!”", [
        ("Visszaszólok", {"hirnev": 3, "@Draco Malfoy": -5, "boldog": 2}),
        ("Lefegyverzem! ⚔", {"parbaj": "Draco Malfoy"}),
        ("Nem törődöm vele", {"boldog": -2, "okos": 1})], haz=["Griffendél"]),
    E("g_piton", "tan", "Piton bájitaltanon 10 pontot von le a Griffendéltől, mert szerinte „túl hangosan lélegzel”. "
                        "A mardekárosok vigyorognak.", [
        ("Lenyelem a dühömet", {"boldog": -3, "hp": -10}),
        ("Visszaszólok", {"esely": 20, "jo": {"hirnev": 6}, "rossz": {"hp": -30, "#Perselus Piton": -8, "hirnev": 2}})],
      (1, 5), ["Griffendél"]),
    E("g_meccsnap", "tan", "Griffendél–Mardekár rangadó előtti este: a két ház diákjai szinte egymásnak esnek a folyosón.", [
        ("Zászlót festek a csapatnak", {"boldog": 4, "kv": 1, "hp": 5}),
        ("Megtréfálom a mardekáros fogót", {"esely": 50, "jo": {"boldog": 6, "hirnev": 3}, "rossz": {"hp": -20}})],
      haz=["Griffendél"]),
    E("g_sarvero", "tan", "Egy mardekáros csúnya szót kiabál egy mugli születésű griffendélesre.", [
        ("Kiállok a barátomért", {"hirnev": 5, "boldog": 2, "kapcs": 6}),
        ("Szólok McGalagony professzornak", {"hp": 10, "#Minerva McGalagony": 4}),
        ("Csendben maradok", {"boldog": -4})], haz=["Griffendél", "Hugrabug", "Hollóhát"]),
    E("m_potter", "tan", "Potter és a barátai megint a figyelem középpontjában. A mardekárosok szerint csak azért, mert ő a "
                         "„híres Harry Potter”.", [
        ("Csatlakozom a gúnyolódáshoz", {"@Harry Potter": -5, "@Draco Malfoy": 5, "hirnev": 2}),
        ("Inkább tanulok, és lekörözöm őket jegyekben", {"okos": 3, "j:Bájitaltan": 3})], haz=["Mardekár"]),
    E("m_kituzo", "tan", "Malfoy kitűzőket osztogat: „Támogasd Cedricet – a VALÓDI roxforti bajnokot!” Ha megnyomod, "
                         "átvált: „POTTER BŰZLIK”.", [
        ("Felveszek egyet", {"@Draco Malfoy": 6, "@Harry Potter": -6, "boldog": 2}),
        ("Nem kell, gyerekes", {"okos": 1})], (4, 4), ["Mardekár"]),
    E("m_pitonpont", "tan", "Piton professzor 10 pontot ad a Mardekárnak egy teljesen átlagos válaszodért.", [
        ("Elégedetten mosolygok", {"hp": 10, "#Perselus Piton": 3})], (1, 5), ["Mardekár"]),
    E("m_griffek", "tan", "Néhány griffendéles gúnyolja a házadat: „Mardekárosok? Mind sötét varázslók lesztek!”", [
        ("Párbajra hívom a hangadót ⚔", {"parbaj": "?"}),
        ("Fölényesen elsétálok", {"hirnev": 2, "boldog": 1}),
        ("Megmutatom, hogy tévednek – segítek egy elsősnek", {"hirnev": 4, "kapcs": 5})], haz=["Mardekár"]),
    E("x_rangado", "tan", "A Griffendél és a Mardekár diákjai megint egymásnak estek a Nagyteremben. Közéjük állsz?", [
        ("Szétválasztom őket", {"hirnev": 4, "hp": 10, "egeszseg": -2}),
        ("Hátradőlök és nézem a műsort", {"boldog": 3})], haz=["Hollóhát", "Hugrabug"]),
    # --- klubhelyiségek ---
    E("k_griff", "tan", "A Kövér Dáma nem enged be a Griffendél-toronyba: elfelejtetted az új jelszót!", [
        ("Megvárom, míg jön valaki", {"boldog": -1, "okos": 1}),
        ("Megpróbálom kitalálni", {"esely": 30, "jo": {"boldog": 4}, "rossz": {"boldog": -2}})], haz=["Griffendél"]),
    E("k_mard", "tan", "A mardekáros klubhelyiség ablakán túl a tó zöld vize hullámzik – az óriás tintahal úszik el mellette.", [
        ("Nézem az üvegen át", {"boldog": 4}), ("Leckét írok a zöldes fényben", {"okos": 3})], haz=["Mardekár"]),
    E("k_hugra", "tan", "A hugrabugos klubhelyiség bejáratánál a hordókon a megfelelő ritmusban kell kopogni. "
                        "Rossz ritmusra ecet zúdul rád!", [
        ("Pontosan kopogok", {"esely": 80, "jo": {"boldog": 2}, "rossz": {"boldog": -3, "egeszseg": -1}}),
        ("Megvárom a társaimat", {"kapcs": 3})], haz=["Hugrabug"]),
    # --- könyvbeli hétköznapok ---
    E("mennyezet", "tan", "A Nagyterem elvarázsolt mennyezete ma pont olyan viharos, mint odakint az ég.", [
        ("Bámulom a villámokat", {"boldog": 2}), ("Elolvasom a Roxfort története erről szóló fejezetét", {"okos": 3})]),
    E("lepcsopentek", "tan", "Péntek van: a mozgó lépcsők ma egészen máshová visznek, mint máskor.", [
        ("Felfedezem, hová jutok", {"okos": 2, "boldog": 2}), ("Rohanok, nehogy elkéssek", {"egeszseg": -1})]),
    E("mrsnorris", "tan", "Mrs. Norris, Frics macskája egy sarokból figyel téged a folyosón.", [
        ("Lassan elhátrálok", {"okos": 1}), ("Megsimogatom", {"esely": 30, "jo": {"boldog": 4}, "rossz": {"hp": -5, "egeszseg": -1}})]),
    E("zonko", "tan", "Roxmortsban a Zonko csínyboltjában vagy: büdösbombák, harapós teáscsészék…", [
        ("Veszek pár csínytárgyat (1 G)", {"g": -1, "boldog": 6}), ("Csak nézelődöm", {"boldog": 2})], (3, 7)),
    E("szentmungo", "tan", "Madam Pomfrey egy szempillantás alatt összeforrasztja a karodat, amit egy rossz bűbáj tört el.", [
        ("Megköszönöm", {"egeszseg": 6}), ("Megkérdezem, hogyan csinálta", {"egeszseg": 4, "okos": 3})]),
    E("hoborcvers", "tan", "Hóborc gúnyverset költ rólad, és a folyosón harsogja.", [
        ("Válaszul én is verset költök róla", {"esely": 50, "jo": {"boldog": 6, "hirnev": 3}, "rossz": {"boldog": -3}}),
        ("Szólok a Véres Bárónak", {"boldog": 3})]),
])
EXPRESSZ = E("expressz", "tan", "Szeptember 1. A King's Cross pályaudvar 9 és ¾-edik vágányáról indul a Roxfort Expressz. "
                                "A büfés boszorkány tolja végig a kocsiját…", [
    ("Veszek csokibékát és mindenízű drazsét (1 G)", {"g": -1, "boldog": 5}),
    ("Fülkét keresek a barátaimmal", {"kapcs": 6, "boldog": 3}),
    ("Egész úton olvasok", {"okos": 3})])
for _ev in (2, 4, 5, 6):
    FIX.setdefault((_ev, 0), EXPRESSZ)
FIX[(1, 2)] = E("gringotts", "tan", "A Reggeli Próféta címlapján: BETÖRTEK A GRINGOTTSBA! A tolvajok egy széfet kutattak át, "
                                    "ami… aznap reggel már üres volt.", [
    ("Lázasan olvasom a cikket", {"okos": 3}), ("Megmutatom a barátaimnak", {"kapcs": 4, "boldog": 2})])
FIX[(2, 2)] = E("fordanglia", "tan", "Az évnyitó estéjén egy repülő Ford Anglia csapódik a Fúriafűzbe! Állítólag két másodéves ült benne.", [
    ("Kirohanok megnézni", {"boldog": 4, "hp": -5}), ("A lakomán maradok", {"egeszseg": 2})])
FIX[(2, 4)] = E("halalnap", "oszi", "Félig Fej Nélküli Nick meghív az 500. halálnapi partijára a pincében. Szürke ételek, "
                                    "fűrészes zenekar, szellemek mindenhol…", [
    ("Elmegyek – ilyet nem lát mindenki!", {"boldog": 4, "okos": 3, "egeszseg": -1}),
    ("Inkább a halloweeni lakomát választom", {"boldog": 5})])
FIX[(3, 2)] = E("engedely", "tan", "Roxmortsi kirándulások! Csakhogy egy szülő vagy gyám aláírása kell az engedélyhez… "
                                   "neked pedig nincsenek szüleid.", [
    ("Megkérem a házvezető tanáromat, hogy írja alá", {"roxmorts": 1, "boldog": 5}, {"hazvezeto": 40}),
    ("Megkérem Dumbledore-t", {"esely": 50, "jo": {"roxmorts": 1, "boldog": 6}, "rossz": {"boldog": -4}}),
    ("Kiszököm egy titkos alagúton", {"esely": 60, "jo": {"roxmorts": 1, "varazs": 2}, "rossz": {"hirnev": -5, "hp": -20}})])
FIX[(3, 6)] = E("kovérdama_kep", "tan", "Valaki összevagdosta a Kövér Dáma portréját! Azt beszélik, Sirius Black járt a kastélyban.", [
    ("A Nagyteremben alszom a többiekkel", {"boldog": -2, "egeszseg": 1}), ("Éjjel nyomozok", {"varazs": 3, "egeszseg": -3})])
FIX[(5, 15)] = E("ikrek", "tan", "Fred és George Weasley seprűn hagyja ott a Roxfortot: tűzijáték, mocsár a folyosón, "
                                 "Umbridge pedig tajtékzik!", [
    ("Tapsolok és ujjongok", {"boldog": 8, "#Dolores Umbridge": -5}), ("Segítek tovább terjeszteni a tűzijátékot", {"boldog": 6, "hp": -10})])
FIX[(6, 3)] = E("nyaklanc", "tan", "Roxmortsban egy lány megérint egy átkozott nyakláncot, és a levegőbe emelkedik! "
                                   "A Szent Mungóba viszik.", [
    ("Segítek a tanároknak", {"hirnev": 5, "hp": 10}), ("Megrémülök és elfutok", {"boldog": -4})])
for _e in ESEMENYEK:
    if _e["id"] == "kopogtato":
        _e["haz"] = ["Hollóhát"]
    if _e["id"] == "roxmorts":
        _e["v"] = [(_x[0], _x[1], {"roxmorts": 1}) if _i < 2 else _x for _i, _x in enumerate(_e["v"])]
    if _e["id"] in ("zonko", "szellemszallas"):
        _e["v"] = [(_x[0], _x[1], dict(_x[2]) if len(_x) > 2 else {}) for _x in _e["v"]]
        _e["v"][0][2]["roxmorts"] = 1
LANC["engedely"] = FIX[(3, 2)]          # ha nem sikerült, minden évben újra próbálkozhatsz
MUNKAK[:] = [(m[0], m[1], m[2], dict(m[3], roxmorts=1)) if m[0] == "seprus" else m for m in MUNKAK]


# ================= 11. KÖR: HANGOK (a játék maga készíti el őket, saját szintetizátorral) =================
import wave
import struct
import shutil
import subprocess
import threading

HANG_MAPPA = os.path.join(MAPPA, "hangok")
HANG_VER = "1"
SR = 22050


def _ures(mp):
    return [0.0] * int(SR * mp)


def _rak(alap, uj, kezd=0.0, hangero=1.0):
    """Hang ráírása egy másikra (keverés) adott időponttól."""
    i0 = int(SR * kezd)
    if len(alap) < i0 + len(uj):
        alap.extend([0.0] * (i0 + len(uj) - len(alap)))
    for i, v in enumerate(uj):
        alap[i0 + i] += v * hangero
    return alap


def _ton(f, mp, hangero=0.5, felhang=(1.0,), lecseng=4.0, attack=0.01, f2=None, vibrato=0.0):
    """Egy hang: f (Hz) → f2-ig csúszhat, felhangokkal, lecsengéssel."""
    n = int(SR * mp)
    out = []
    fazis = 0.0
    for i in range(n):
        t = i / SR
        ff = f if f2 is None else f + (f2 - f) * (i / n)
        if vibrato:
            ff *= 1 + vibrato * math.sin(2 * math.pi * 6 * t)
        fazis += 2 * math.pi * ff / SR
        v = sum(a * math.sin(fazis * (k + 1)) for k, a in enumerate(felhang))
        burok = min(1.0, t / attack) * math.exp(-lecseng * t)
        out.append(v * burok * hangero)
    return out


def _zaj(mp, hangero=0.5, lecseng=6.0, simit=0.0, felfut=0.0):
    out, elozo = [], 0.0
    n = int(SR * mp)
    for i in range(n):
        t = i / SR
        x = random.uniform(-1, 1)
        elozo = elozo * simit + x * (1 - simit)        # egyszerű aluláteresztés
        burok = (min(1.0, t / felfut) if felfut else 1.0) * math.exp(-lecseng * t)
        out.append(elozo * burok * hangero)
    return out


REZ = (1.0, 0.6, 0.45, 0.3, 0.2, 0.12)          # rézfúvós-szerű felhangok
HARANG = (1.0, 0.0, 0.0, 0.35, 0.0, 0.0, 0.0, 0.15)


def _hangok_recept():
    r = {}
    r["kattintas"] = _rak(_zaj(0.04, 0.35, 60), _ton(1800, 0.03, 0.15, lecseng=80))
    s = _ton(98, 0.45, 0.6, felhang=(1, 0.5, 0.25), lecseng=7)                         # mély „dobbanás”
    _rak(s, _ton(330, 0.5, 0.18, felhang=REZ, lecseng=3, attack=0.08, f2=495), 0.08)    # emelkedő réz
    _rak(s, _zaj(0.25, 0.15, 14, simit=0.85), 0.0)
    r["fokusz_indit"] = s
    s = _ton(65, 0.6, 0.5, felhang=(1, 0.4), lecseng=6)                                 # üstdob
    for i, f in enumerate((261.6, 329.6, 392.0)):
        _rak(s, _ton(f, 0.35, 0.16, felhang=REZ, lecseng=3, attack=0.03), 0.05 + i * 0.13)
    for f in (523.3, 659.3, 784.0):
        _rak(s, _ton(f, 1.1, 0.13, felhang=REZ, lecseng=2.2, attack=0.05), 0.45)
    r["fokusz_kesz"] = s
    s = _ton(600, 0.4, 0.25, felhang=(1, 0.3), lecseng=5, f2=2400)
    for i in range(10):
        _rak(s, _ton(random.uniform(2500, 4500), 0.08, 0.08, lecseng=30), 0.05 + i * 0.035)
    r["varazslat"] = s
    s = []
    for i, f in enumerate((523.3, 659.3, 784.0, 1046.5, 1318.5)):
        _rak(s, _ton(f, 0.6, 0.2, felhang=HARANG, lecseng=5), i * 0.09)
    r["varazs_tanul"] = s
    r["talalat"] = _rak(_zaj(0.22, 0.6, 18, simit=0.5), _ton(90, 0.2, 0.5, lecseng=15))
    s = _ton(180, 0.5, 0.3, felhang=(1, 0.5, 0.2), lecseng=3, vibrato=0.03)
    _rak(s, _zaj(0.45, 0.25, 5, simit=0.93, felfut=0.1))
    r["pajzs"] = s
    s = []
    for t0, f, d in ((0, 392, 0.15), (0.16, 523.3, 0.15), (0.32, 659.3, 0.15), (0.48, 784, 0.7)):
        _rak(s, _ton(f, d + 0.3, 0.2, felhang=REZ, lecseng=2.5, attack=0.02), t0)
        _rak(s, _ton(f / 2, d + 0.3, 0.1, felhang=REZ, lecseng=2.5, attack=0.02), t0)
    r["gyozelem"] = s
    s = []
    for i, f in enumerate((329.6, 293.7, 261.6, 196.0)):
        _rak(s, _ton(f, 0.6, 0.22, felhang=(1, 0.3, 0.1), lecseng=2.5, attack=0.03, vibrato=0.01), i * 0.32)
    r["vereseg"] = s
    s = _ton(2093, 0.25, 0.18, felhang=HARANG, lecseng=12)
    _rak(s, _ton(2637, 0.3, 0.16, felhang=HARANG, lecseng=10), 0.07)
    r["penz"] = s
    s = _ton(880, 0.7, 0.18, felhang=HARANG, lecseng=4)
    _rak(s, _ton(659.3, 0.9, 0.18, felhang=HARANG, lecseng=3.5), 0.18)
    r["esemeny"] = s
    s = _zaj(0.35, 0.25, 8, simit=0.9, felfut=0.08)
    _rak(s, _ton(392, 0.8, 0.12, felhang=HARANG, lecseng=3), 0.15)
    r["kor"] = s
    s = _zaj(1.1, 0.35, 2.2, simit=0.8, felfut=0.15)                                     # tömeg
    _rak(s, _ton(440, 0.6, 0.2, felhang=REZ, lecseng=2, attack=0.03))
    _rak(s, _ton(554, 0.6, 0.15, felhang=REZ, lecseng=2, attack=0.03), 0.2)
    r["gol"] = s
    s = []
    for i in range(14):
        _rak(s, _ton(2800 + 300 * math.sin(i), 0.05, 0.12, lecseng=25), i * 0.03)
    r["cikesz"] = s
    s = _zaj(1.0, 0.8, 3.5, simit=0.75)
    _rak(s, _ton(55, 0.9, 0.6, felhang=(1, 0.5), lecseng=3.5))
    r["robbanas"] = s
    s = []
    for i, f in enumerate((784, 988, 1175, 1568, 1976, 2349)):
        _rak(s, _ton(f, 0.5, 0.15, felhang=HARANG, lecseng=6), i * 0.06)
    r["erem"] = s
    r["hiba"] = _ton(140, 0.28, 0.25, felhang=(1, 0, 0.33, 0, 0.2, 0, 0.14), lecseng=6)
    s = []
    for i in range(6):
        f = random.uniform(250, 500)
        _rak(s, _ton(f, 0.09, 0.18, lecseng=25, f2=f * 2.2), i * 0.07 + random.uniform(0, 0.02))
    r["buborek"] = s
    s = _ton(659.3, 0.18, 0.2, felhang=HARANG, lecseng=10)
    _rak(s, _ton(880, 0.4, 0.2, felhang=HARANG, lecseng=6), 0.1)
    r["jo"] = s
    s = _zaj(1.3, 0.5, 1.8, simit=0.95, felfut=0.25)
    _rak(s, _ton(70, 1.2, 0.5, felhang=(1, 0.7, 0.5, 0.3, 0.2), lecseng=1.8, vibrato=0.08, attack=0.2))
    r["boss"] = s
    s = _ton(900, 0.12, 0.2, lecseng=12, f2=1300)
    _rak(s, _ton(1000, 0.15, 0.2, lecseng=10, f2=1500), 0.16)
    r["allat"] = s
    return r


def hangok_elkeszit():
    """Elkészíti a hangfájlokat a hangok/ mappába (csak egyszer).
    Ha a játék mappája nem írható (pl. telepített változat), a felhasználó saját mappáját használja."""
    global HANG_MAPPA
    try:
        _hangok_elkeszit()
    except OSError:
        HANG_MAPPA = os.path.join(os.path.expanduser("~"), ".legacy_of_wizards", "hangok")
        _hangok_elkeszit()


def _hangok_elkeszit():
    jel = os.path.join(HANG_MAPPA, f"kesz_{HANG_VER}.txt")
    if os.path.exists(jel):
        return
    os.makedirs(HANG_MAPPA, exist_ok=True)
    random.seed(7)
    for nev, minta in _hangok_recept().items():
        csucs = max(0.001, max(abs(x) for x in minta))
        szorzo = min(1.0, 0.85 / csucs)
        with wave.open(os.path.join(HANG_MAPPA, nev + ".wav"), "w") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * szorzo)) * 32000)) for x in minta))
    random.seed()
    with open(jel, "w") as f:
        f.write("A hangokat a Legacy of Wizards saját szintetizátora készítette.\n")


LEJATSZO = next((p for p in ("paplay", "pw-play", "aplay") if shutil.which(p)), None)
BEALLITAS = os.path.join(MENTES_MAPPA, "beallitas.json")


# ---------- JÁTÉKLOGIKA ----------
def mix(c1, c2, t):
    """Két szín keverése (t=0: c1, t=1: c2)."""
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def datum(kor):
    """26 kör = 1 év. Az 1. év 1991. szeptember 1-jén kezdődik. Visszaad: (évfolyam, szöveg, kör az éven belül)."""
    ev = (kor - 1) // 26 + 1
    k = (kor - 1) % 26
    eleje = datetime.date(1990 + ev, 9, 1) + datetime.timedelta(days=14 * k)
    vege = eleje + datetime.timedelta(days=13)
    if eleje.month == vege.month:
        sz = f"{eleje.year}. {HONAP[eleje.month - 1]} {eleje.day}–{vege.day}."
    else:
        sz = f"{eleje.year}. {HONAP[eleje.month - 1]} {eleje.day}. – {HONAP[vege.month - 1]} {vege.day}."
    return ev, f"{ev}. évfolyam · {sz}", k


def idoszak(k):
    return {4: "oszi", 8: "teli", 16: "tavaszi"}.get(k, "nyar" if k >= 20 else "tan")


IDO_NEV = {"tan": "", "oszi": "Őszi szünet", "teli": "Téli szünet – karácsony a kastélyban",
           "tavaszi": "Tavaszi szünet", "nyar": "☀ Nyári szünet a kastélyban"}


def rovid(nev):
    return nev.split()[0] if not nev.startswith(("Madam", "Crak", "Monstro")) else nev


def hat_szoveg(h):
    if "esely" in h:
        alap = {k: v for k, v in h.items() if k not in ("esely", "jo", "rossz")}
        sz = f"{h['esely']}% esély: {hat_szoveg(h['jo'])} / ha nem: {hat_szoveg(h['rossz'])}"
        return (hat_szoveg(alap) + "; " + sz) if alap else sz
    r = []
    for k, v in h.items():
        if k == "parbaj":
            r.append("⚔ PÁRBAJ!")
            continue
        if k in ("jel", "lanc", "vadol"):
            continue
        if k == "roxmorts":
            r.append("roxmortsi engedély!")
            continue
        if k == "rajtautes":
            r.append("⚔ HÁROM ELLENFÉL!")
            continue
        if k == "iskolakozi":
            r.append("iskolaközi verseny!")
            continue
        if k == "parbajverseny":
            r.append("⚔ PÁRBAJVERSENY!")
            continue
        if k == "nyom":
            r.append("egy új nyom")
            continue
        if k == "hely":
            r.append(f"titkos hely: {HELYEK[v][0]}")
            continue
        if k == "hp":
            r.append(f"{'+' if v > 0 else ''}{v} házpont")
            continue
        if k == "vp":
            n = "VP"
        elif k == "g":
            n = "G"
        elif k == "kv":
            n = "Kviddics"
        elif k == "kapcs":
            n = "kapcsolat valakivel"
        elif k == "akcio":
            n = "akció minden körben"
        elif k.startswith("j:"):
            n = k[2:] + " (jegy)"
        elif k[0] == "@":
            n = "kapcs. " + rovid(k[1:])
        elif k[0] == "#":
            n = k[1:].split()[-1]
        else:
            n = NEV_CSIK[k]
        r.append(f"{'+' if v > 0 else ''}{v} {n}")
    return ", ".join(r)


def uj_jatek(nev, nem, ver, nemz):
    s = {"egeszseg": 70, "boldog": 55, "okos": 35, "varazs": 25, "hirnev": 15}
    vp = 5
    if ver == "Aranyvérű":
        s["hirnev"] += 15; vp += 5
        penz = {"erszeny": 10, "szef": 100}
    elif ver == "Félvér":
        s["boldog"] += 5; s["varazs"] += 5; vp += 2
        penz = {"erszeny": 10, "szef": 50}
    else:
        s["okos"] += 15
        penz = {"erszeny": 0, "szef": 0}
    nyelv_t, bonusz, _ = NEMZETEK[nemz]
    for k, v in bonusz.items():
        s[k] += v
    A = {"nev": nev, "nem": nem, "ver": ver, "nemz": nemz, "haz": None, "kor": 1, "vp": vp, "s": s,
         "elozo": dict(s), "varazs": [], "fokusz": {"kesz": [], "fut": None, "hatra": 0},
         "esemeny_kor": 0, "esemeny": None, "volt": [],
         "penz": penz, "osztondij": ver == "Mugli-ivadék", "szoba": [], "akcio": AKCIO_KOR,
         "diak": {}, "tanar": {}, "nyelv": {n: nyelv_t.get(n, 0) for n in NYELVEK},
         "kviddics": {"szerep": None, "ugyes": 0}, "konyv": 0, "konyvek": 0,
         "fokusz2": {"kesz": [], "fut": None, "hatra": 0}, "akcio_plusz": 0, "bizonyitvanyok": [],
         "hazpont": {h: 0 for h in HAZAK}, "szamlalo": {}, "eremek": [], "elismeres": [], "helyek": [],
         "jelek": {}, "kesz_jel": [], "lanc": None, "nyomok": {}, "rang": None, "idojaras": "napos", "kozos_ver": KOZOS_VER,
         "taktikak": list(ALAP_TAKTIKAK), "sajat_taktikak": {}, "kihivas": None, "allatnev": {}, "allat_xp": {}, "roxmorts": False,
         "jegy": {t: 52 + s["okos"] // 6 for t in aktiv_targyak(1)},
         "naplo": [["1. évfolyam · 1991. szeptember 1.", "Megérkeztél a Roxfort Expresszel. Szüleid nincsenek – "
                                                         "a kastély lesz az otthonod, nyáron is."]]}
    A["jegy_eleje"] = dict(A["jegy"])
    if ver == "Mugli-ivadék":
        A["naplo"].insert(0, ["1. évfolyam · 1991. szeptember 1.", "Nincs pénzed, de a Roxforti Ösztöndíjprogram "
                              f"{OSZTONDIJ_EV}. évig kifizeti a tanszereidet. Addig pénzt kell keresned "
                              "(Tevékenység fül: munkák, könyvírás)."])
    else:
        A["naplo"].insert(0, ["1. évfolyam · 1991. szeptember 1.", f"Gringotts-széfedben {penz['szef']} galleon van, "
                              f"az erszényedben {penz['erszeny']}. A tanszereket már megvetted az Abszol úton."])
    return A


def javit(A):
    """Régebbi mentések kiegészítése az új adatokkal."""
    A.setdefault("nemz", "Brit")
    A.setdefault("elozo", dict(A["s"]))
    A.setdefault("volt", [])
    A.setdefault("esemeny", None)
    A.pop("esemeny_i", None)
    A.setdefault("penz", {"erszeny": 10, "szef": {"Aranyvérű": 100, "Félvér": 50}.get(A["ver"], 0)})
    A.setdefault("osztondij", A["ver"] == "Mugli-ivadék")
    A.setdefault("szoba", [])
    A.setdefault("akcio", AKCIO_KOR)
    A.setdefault("diak", {})
    A.setdefault("tanar", {})
    A.setdefault("nyelv", {n: 0 for n in NYELVEK})
    A.setdefault("kviddics", {"szerep": None, "ugyes": 0})
    A.setdefault("konyv", 0)
    A.setdefault("konyvek", 0)
    A.setdefault("fokusz2", {"kesz": [], "fut": None, "hatra": 0})
    A.setdefault("akcio_plusz", 0)
    A.setdefault("bizonyitvanyok", [])
    A.setdefault("jegy", {t: 45 + A["s"]["okos"] // 6 for t in aktiv_targyak(datum(A["kor"])[0], A)})
    A.setdefault("jegy_eleje", dict(A["jegy"]))
    for k, v in (("hazpont", {h: 0 for h in HAZAK}), ("szamlalo", {}), ("eremek", []), ("elismeres", []),
                 ("helyek", []), ("jelek", {}), ("kesz_jel", []), ("lanc", None), ("nyomok", {}), ("rang", None),
                 ("idojaras", "napos")):
        A.setdefault(k, v)
    if A.get("kozos_ver") != KOZOS_VER:          # a közös fa megújult (100 fókusz): VP vissza
        F2 = A["fokusz2"]
        regi_akcio = {"k3", "k17", "k22"}
        A["akcio_plusz"] = max(0, A["akcio_plusz"] - len(regi_akcio & set(F2["kesz"])))
        A["vp"] += 3 * (len(F2["kesz"]) + (1 if F2["fut"] else 0))
        A["fokusz2"] = {"kesz": [], "fut": None, "hatra": 0}
        A["kozos_ver"] = KOZOS_VER
    if A.get("haz"):
        A["diak"].setdefault(ELLENSEG, -30)
    A.setdefault("taktikak", list(ALAP_TAKTIKAK))
    A.setdefault("sajat_taktikak", {})
    A.setdefault("kihivas", None)
    A.setdefault("roxmorts", datum(A["kor"])[0] > 3)
    A.setdefault("allatnev", {})
    A.setdefault("allat_xp", {})
    for tid in A["szoba"]:
        if tid in ALLATOK and tid not in A["allatnev"]:
            A["allatnev"][tid] = random.choice(ALLAT_NEVEK.get(tid, ["Pamacs"]))
            A["allat_xp"].setdefault(tid, 0)
    for tid in A["szoba"]:
        for tk_ in BOLT_ID.get(tid, {}).get("taktika", []):
            if tk_ not in A["taktikak"]:
                A["taktikak"].append(tk_)
    return A


# ---------- ABLAK ----------
class Jatek:
    def __init__(self, root):
        self.root = root
        root.title("Legacy of Wizards")
        root.geometry(f"940x{min(840, root.winfo_screenheight() - 60)}")
        root.minsize(840, 600)
        root.configure(bg=EJ)
        self.A = None
        self.ful = "naplo"
        keret = tk.Frame(root, bg=TINTA2, padx=3, pady=3)
        keret.pack(fill="both", expand=True, padx=22, pady=18)
        self.lap = tk.Frame(keret, bg=PAPIR, padx=30, pady=18,
                            highlightthickness=6, highlightbackground=PAPIR2)
        self.lap.pack(fill="both", expand=True)
        self.hang_be = True
        try:
            with open(BEALLITAS, encoding="utf-8") as f:
                self.hang_be = json.load(f).get("hang", True)
        except (OSError, ValueError):
            pass
        threading.Thread(target=hangok_elkeszit, daemon=True).start()
        self.kezdo()

    # --- segédek ---
    def torol(self):
        if getattr(self, "anim_id", None):
            self.root.after_cancel(self.anim_id)
            self.anim_id = None
        for s in ("<Button-4>", "<Button-5>", "<MouseWheel>"):
            self.root.unbind_all(s)
        for s in ("<Left>", "<Right>", "<Up>", "<Down>", "<space>"):
            self.root.unbind(s)
        for w in self.lap.winfo_children():
            w.destroy()

    def cimke(self, szulo, szoveg, font=SZOV, fg=TINTA, **kw):
        return tk.Label(szulo, text=szoveg, font=font, fg=fg, bg=szulo["bg"], **kw)

    def hang(self, nev):
        """Hang lejátszása a háttérben (ha be van kapcsolva)."""
        if not getattr(self, "hang_be", True):
            return
        ut = os.path.join(HANG_MAPPA, nev + ".wav")
        if not os.path.exists(ut):
            return
        try:
            if os.name == "nt":
                import winsound
                winsound.PlaySound(ut, winsound.SND_FILENAME | winsound.SND_ASYNC)
            elif LEJATSZO:
                subprocess.Popen([LEJATSZO, ut], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass

    def hang_kapcsol(self):
        self.hang_be = bool(self.hang_var.get())
        os.makedirs(MENTES_MAPPA, exist_ok=True)
        with open(BEALLITAS, "w", encoding="utf-8") as f:
            json.dump({"hang": self.hang_be}, f)
        if self.hang_be:
            self.hang("varazs_tanul")

    def gomb(self, szulo, szoveg, parancs, bg=PAPIR2, fg=TINTA, font=SZOV, **kw):
        if parancs:
            eredeti = parancs
            parancs = lambda: (self.hang("kattintas"), eredeti())
        return tk.Button(szulo, text=szoveg, command=parancs, bg=bg, fg=fg, font=font,
                         activebackground=ARANY, activeforeground="white", relief="ridge",
                         bd=2, cursor="hand2", disabledforeground="#a08f6a", **kw)

    def kerek(self, c):
        """Egérgörgő + görgetősáv egy vásznon (Canvas)."""
        def fel(_e):
            c.yview_scroll(-2, "units")

        def le(_e):
            c.yview_scroll(2, "units")

        def win(e):
            c.yview_scroll(-1 if e.delta > 0 else 1, "units")

        def be(_e):
            self.root.bind_all("<Button-4>", fel)
            self.root.bind_all("<Button-5>", le)
            self.root.bind_all("<MouseWheel>", win)

        def ki(_e):
            for s in ("<Button-4>", "<Button-5>", "<MouseWheel>"):
                self.root.unbind_all(s)
        c.bind("<Enter>", be)
        c.bind("<Leave>", ki)

    def gorgeto(self, szulo=None):
        """Görgethető terület görgetősávval – ebbe kerül a fül tartalma."""
        p = szulo or self.panel
        c = tk.Canvas(p, bg=PAPIR, highlightthickness=0)
        sb = tk.Scrollbar(p, orient="vertical", command=c.yview, width=18, bg=PAPIR2,
                          troughcolor=PAPIR, activebackground=ARANY)
        c.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        c.pack(side="left", fill="both", expand=True)
        belso = tk.Frame(c, bg=PAPIR)
        w = c.create_window(0, 0, window=belso, anchor="nw")
        belso.bind("<Configure>", lambda e: c.configure(scrollregion=c.bbox("all")))
        c.bind("<Configure>", lambda e: c.itemconfigure(w, width=e.width))
        self.kerek(c)
        return belso

    def csik(self, szulo, ertek, maxi=100, szel=140, szin=ARANY):
        c = tk.Canvas(szulo, width=szel, height=10, bg=PAPIR2, highlightthickness=0)
        c.create_rectangle(0, 0, szel * max(0, min(maxi, ertek)) / maxi, 10, fill=szin, width=0)
        return c

    def szakasz(self, szulo, cim, alcim=""):
        self.cimke(szulo, cim, FEJ, VOROS).pack(anchor="w", padx=8, pady=(10, 0))
        if alcim:
            self.cimke(szulo, alcim, KIS_D, TINTA2, wraplength=740, justify="left").pack(anchor="w", padx=8)
        tk.Frame(szulo, bg=TINTA2, height=1).pack(fill="x", padx=8, pady=(2, 4))

    def ment(self):
        os.makedirs(MENTES_MAPPA, exist_ok=True)
        with open(AUTO_MENTES, "w", encoding="utf-8") as f:
            json.dump(self.A, f, ensure_ascii=False, indent=1)

    @staticmethod
    def betolt(ut=AUTO_MENTES):
        try:
            with open(ut, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None

    def log(self, t):
        self.A["naplo"].insert(0, [datum(self.A["kor"])[1], t])
        del self.A["naplo"][150:]

    def hat(self, h):
        A = self.A
        for k, v in h.items():
            if k == "vp":
                A["vp"] = max(0, A["vp"] + v)
            elif k == "g":
                A["penz"]["erszeny"] = max(0, A["penz"]["erszeny"] + v)
            elif k == "kv":
                A["kviddics"]["ugyes"] = max(0, min(100, A["kviddics"]["ugyes"] + v))
            elif k in ("esely", "jo", "rossz", "parbaj", "nyom", "vadol", "parbajverseny", "iskolakozi", "rajtautes"):
                continue
            elif k == "roxmorts":
                A["roxmorts"] = True
                self.log("✦ Megkaptad a roxmortsi engedélyt! Mostantól mehetsz a roxmortsi hétvégékre.")
            elif k == "hp":
                A["hazpont"][A["haz"]] = A["hazpont"].get(A["haz"], 0) + v
            elif k == "jel":
                A["jelek"].setdefault(v, A["kor"])
            elif k == "lanc":
                A["lanc"] = v
            elif k == "hely":
                if v not in A["helyek"]:
                    A["helyek"].append(v)
                    self.log(f"✦ TITKOS HELYET FEDEZTÉL FEL: {HELYEK[v][0]}! (Tevékenység fül → Titkos helyek)")
            elif k == "akcio":
                A["akcio_plusz"] += v
                A["akcio"] += v
            elif k == "kapcs":
                jo = [n for n, pt in A["diak"].items() if pt > -20]
                if jo:
                    n = random.choice(jo)
                    A["diak"][n] = max(-100, min(100, A["diak"][n] + v))
            elif k.startswith("j:"):
                A["jegy"][k[2:]] = max(0, min(100, A["jegy"].get(k[2:], 50) + v))
            elif k[0] == "@":
                ellen_haz = ELLENSEGES_HAZ.get(A["haz"]) == DIAKOK.get(k[1:], ("", 1))[0]
                if ellen_haz and v > 0:
                    v = max(1, v // 2)
                A["diak"][k[1:]] = max(-100, min(100, A["diak"].get(k[1:], 0) + v))
                if ellen_haz:                                        # griffendél–mardekár: legfeljebb semleges
                    A["diak"][k[1:]] = min(A["diak"][k[1:]], 10)
                if A["haz"] == "Mardekár" and k[1:] in HARRY_TRIO:      # mardekárosként mindig ellenük vagy
                    A["diak"][k[1:]] = min(A["diak"][k[1:]], -20)
            elif k[0] == "#":
                A["tanar"][k[1:]] = max(0, min(100, A["tanar"].get(k[1:], 10) + v))
            else:
                if v > 0 and A["s"][k] >= 75:          # fent már nehezebb fejlődni
                    v = max(1, v // 2)
                A["s"][k] = max(0, min(100, A["s"][k] + v))

    def felt_ok(self, f):
        """Teljesül-e egy feltétel? Visszaad: (igen/nem, magyarázat)."""
        A = self.A
        for k, v in (f or {}).items():
            if k == "varazslat" and v not in A["varazs"]:
                return False, f"kell: {VARAZS_NEV[v]}"
            if k == "nyelv" and A["nyelv"].get(v[0], 0) < v[1]:
                return False, f"kell: {v[0]} {v[1]}"
            if k == "g" and A["penz"]["erszeny"] < v:
                return False, f"kell: {v} G"
            if k == "hazvezeto" and A["tanar"].get(HAZVEZETO[A["haz"]], 0) < v:
                return False, f"kell: {v} pont a házvezetődnél"
            if k == "roxmorts" and not A.get("roxmorts"):
                return False, "kell: roxmortsi engedély"
            if k == "csapat" and not A["kviddics"]["szerep"]:
                return False, "kell: kviddicscsapat"
            if k == "ev" and datum(A["kor"])[0] < v:
                return False, f"{v}. évtől"
            if k in NEV_CSIK and A["s"][k] < v:
                return False, f"kell: {NEV_CSIK[k]} {v}"
        return True, ""

    def ev(self):
        return datum(self.A["kor"])[0]

    def ido(self):
        return idoszak(datum(self.A["kor"])[2])

    def fa(self):
        return FOKUSZFAK[self.A["haz"]]

    def ar(self, v):
        """Varázslat ára (Griffendél: párbaj -2 VP; Latin 50+: -1 VP)."""
        a = v["ar"]
        if self.A["haz"] == "Griffendél" and v["kat"] == "Párbaj":
            a -= 2
        if self.A["nyelv"].get("Latin", 0) >= 50:
            a -= 1
        return max(1, a)

    def f_kor(self, f):
        """Fókusz hossza (Hollóhát: 1 körrel rövidebb)."""
        return max(1, f["kor"] - 1) if self.A["haz"] == "Hollóhát" else f["kor"]

    def esem_hatas(self, h):
        """Hugrabug: az események rossz hatása feleakkora (de legalább -1)."""
        if self.A["haz"] == "Hugrabug":
            return {k: (self.esem_hatas(v) if k in ("jo", "rossz") else
                        v // 2 if isinstance(v, int) and v < 0 and k in NEV_CSIK else v) for k, v in h.items()}
        return h

    # --- 1. KEZDŐ KÖNYVLAP ---
    def kezdo(self):
        self.torol()
        self.cimke(self.lap, "Legacy of Wizards", CIM).pack()
        self.cimke(self.lap, "Egy élet a varázslóiskola falai között – 1991", SZOV_D, TINTA2).pack()
        self.cimke(self.lap, "✦   ✦   ✦", FEJ, ARANY).pack(pady=4)

        self.cimke(self.lap, "Írd ide a neved, ifjú varázsló:", FEJ, TINTA2).pack(anchor="w", pady=(4, 0))
        self.nev_var = tk.StringVar()
        e = tk.Entry(self.lap, textvariable=self.nev_var, font=NEV, fg=TINTA, bg=PAPIR,
                     relief="flat", insertbackground=TINTA, justify="center")
        e.pack(fill="x")
        tk.Frame(self.lap, bg=TINTA, height=2).pack(fill="x")   # a vonal
        e.focus_set()

        self.nem = tk.StringVar()
        self.ver = tk.StringVar()
        self.nemz = tk.StringVar(value="Brit")
        self.sor_nem = self.valaszto_sor("Fiú vagy lány?", self.nem,
                                         [("Fiú", ""), ("Lány", "")], self.nem_kesz)
        self.sor_ver = self.valaszto_sor("Milyen a véred?", self.ver,
                                         [("Aranyvérű", "100 G széf + 10 G"),
                                          ("Félvér", "50 G széf + 10 G"),
                                          ("Mugli-ivadék", "0 G, ösztöndíj, +Okosság")], self.ver_kesz)
        # nemzetiség
        self.sor_nemz = tk.Frame(self.lap, bg=PAPIR)
        self.cimke(self.sor_nemz, "Nemzetiség:", FEJ, TINTA2).pack(anchor="w", pady=(10, 2))
        racs = tk.Frame(self.sor_nemz, bg=PAPIR)
        racs.pack(fill="x")
        for i, n in enumerate(NEMZETEK):
            tk.Radiobutton(racs, text=n, variable=self.nemz, value=n, indicatoron=False, font=KIS,
                           bg=PAPIR2, fg=TINTA, selectcolor=ARANY, activebackground=ARANY, relief="ridge",
                           bd=2, pady=3, cursor="hand2", command=self.nemz_info
                           ).grid(row=i // 5, column=i % 5, sticky="we", padx=2, pady=2)
            racs.columnconfigure(i % 5, weight=1)
        self.nemz_cimke = self.cimke(self.sor_nemz, NEMZETEK["Brit"][2], KIS_D, TINTA2)
        self.nemz_cimke.pack(anchor="w")

        self.sor_gomb = tk.Frame(self.lap, bg=PAPIR)
        self.gomb(self.sor_gomb, "Beiratkozom  ✒", self.beiratkozas, bg=VOROS, fg="#f3e2b5",
                  font=FEJ, padx=24, pady=4).pack(pady=8)

        van = self.betolt()
        if van and van.get("haz"):
            self.folyt = tk.Frame(self.lap, bg=PAPIR)
            self.folyt.pack(side="bottom", pady=4)
            self.gomb(self.folyt, f"Folytatás: {van['nev']}  ({datum(van['kor'])[1]})",
                      lambda: self.folytat(van), bg=TINTA, fg=PAPIR, font=FEJ2, padx=14).pack()

        self.nev_var.trace_add("write", self.nev_irva)

    def valaszto_sor(self, kerdes, valtozo, opciok, kesz):
        """Egy sor kérdés + választógombok; eleinte rejtve."""
        f = tk.Frame(self.lap, bg=PAPIR)
        self.cimke(f, kerdes, FEJ, TINTA2).pack(anchor="w", pady=(10, 3))
        sor = tk.Frame(f, bg=PAPIR)
        sor.pack(fill="x")
        for nev, magy in opciok:
            szoveg = nev + (f"\n{magy}" if magy else "")
            tk.Radiobutton(sor, text=szoveg, variable=valtozo, value=nev, indicatoron=False,
                           font=SZOV, bg=PAPIR2, fg=TINTA, selectcolor=ARANY, activebackground=ARANY,
                           relief="ridge", bd=2, padx=8, pady=5, cursor="hand2",
                           command=kesz).pack(side="left", expand=True, fill="x", padx=4)
        return f

    def nev_irva(self, *_):
        if len(self.nev_var.get().strip()) >= 2 and not self.sor_nem.winfo_ismapped():
            self.sor_nem.pack(fill="x")

    def nem_kesz(self):
        if not self.sor_ver.winfo_ismapped():
            self.sor_ver.pack(fill="x")

    def ver_kesz(self):
        if not self.sor_nemz.winfo_ismapped():
            self.sor_nemz.pack(fill="x")
            self.sor_gomb.pack()

    def nemz_info(self):
        self.nemz_cimke.configure(text=NEMZETEK[self.nemz.get()][2])

    def beiratkozas(self):
        nev = self.nev_var.get().strip()
        if len(nev) < 2 or not self.nem.get() or not self.ver.get():
            return
        if self.betolt() and not messagebox.askyesno("Új játék", "Van már mentett játék. Felülírod?"):
            return
        self.A = uj_jatek(nev, self.nem.get(), self.ver.get(), self.nemz.get())
        self.suveg()

    def folytat(self, adat):
        self.A = javit(adat)
        self.fo()

    # --- 2. A NAGYTEREM ÉS A TESZLEK SÜVEG ---
    def suveg(self):
        self.torol()
        c = tk.Canvas(self.lap, bg="#120e24", highlightthickness=0)
        c.pack(fill="both", expand=True)
        self.root.update_idletasks()
        W, H = c.winfo_width(), c.winfo_height()
        if W < 200 or H < 200:
            W, H = 780, 580
        self.sc, self.W, self.H, self.t = c, W, H, 0.0
        self.start = time.time()
        self.EG = "#1d1636"                       # a mennyezet színe (ebbe halványul minden)

        for i in range(40):
            y0 = i * H * 0.72 / 40
            c.create_rectangle(0, y0, W, y0 + H * 0.72 / 40 + 1, fill=mix("#0b0820", "#2b2146", i / 40), width=0)
        self.csillagok = []
        for _ in range(70):
            x, y, r = random.uniform(0, W), random.uniform(0, H * 0.6), random.choice((1, 1, 2))
            self.csillagok.append(c.create_oval(x, y, x + r, y + r, fill="#cfc6ff", width=0))
        c.create_rectangle(0, H * 0.72, W, H, fill="#24180f", width=0)
        for d in (0, 1):
            xs = [0, W * 0.2, W * 0.27, W * 0.13] if d == 0 else [W, W * 0.8, W * 0.73, W * 0.87]
            c.create_polygon(xs[0], H, xs[1], H * 0.72, xs[2], H * 0.72, xs[3], H, fill="#4a3020", outline="#2e1d12")

        self.gyertyak = []
        for _ in range(18):
            x = random.choice((random.uniform(15, W * 0.33), random.uniform(W * 0.67, W - 15)))
            y = random.uniform(25, H * 0.45)
            glow = c.create_oval(0, 0, 0, 0, fill="#ffcc55", outline="", stipple="gray12")
            test = c.create_rectangle(0, 0, 0, 0, fill="#efe6cc", width=0)
            lang = c.create_oval(0, 0, 0, 0, fill="#ffd36b", width=0)
            self.gyertyak.append((glow, test, lang, x, y, random.uniform(0, 6.3)))

        hx, hy = W / 2, H * 0.40
        self.hx, self.hy = hx, hy
        for lx in (-40, -15, 15, 40):
            c.create_line(hx + lx * 0.9, hy + 50, hx + lx * 1.2, hy + 128, fill="#3d2616", width=6)
        c.create_oval(hx - 58, hy + 38, hx + 58, hy + 62, fill="#5a3a22", outline="#3d2616", width=2)

        self.korok = [c.create_oval(0, 0, 0, 0, outline=ARANY, width=2) for _ in range(4)]
        c.create_oval(hx - 72, hy + 16, hx + 72, hy + 46, fill="#4b3a24", outline="#2e2214", width=2)
        self.kup = c.create_polygon(0, 0, 0, 0, fill="#5b4630", outline="#2e2214", width=2, smooth=True)
        c.create_line(hx - 26, hy - 8, hx - 8, hy - 3, fill="#2e2214", width=3, smooth=True)
        c.create_line(hx + 8, hy - 3, hx + 24, hy - 9, fill="#2e2214", width=3, smooth=True)
        self.szaj = c.create_line(0, 0, 0, 0, fill="#1f160c", width=4, smooth=True)
        self.szikrak = []

        self.suttog = c.create_text(W / 2, 38, text="", font=("Z003", 24), fill=self.EG, width=W - 40)
        nev = self.A["nev"]
        self.uzenetek = [(0.8, f"Hmm… {nev}…"),
                         (3.4, "Látok bátorságot… eszet… hűséget… és ravaszságot is…"),
                         (6.2, "Nehéz eset. Válassz hát te – én figyelek…")]
        self.hazak_ido = [7.4, 8.0, 8.6, 9.2]
        self.hazak_kesz = 0
        self.kepek = []
        self.anim()

    def suveg_kup(self, leng):
        hx, hy = self.hx, self.hy
        return [hx - 44, hy + 30, hx - 30, hy - 20, hx - 16, hy - 62, hx + 4 + leng, hy - 92,
                hx + 34 + leng * 1.6, hy - 98, hx + 14, hy - 66, hx + 30, hy - 18, hx + 44, hy + 30]

    def szikra(self, x, y, szor=1.0):
        r = random.uniform(1.5, 3.2)
        i = self.sc.create_oval(x - r, y - r, x + r, y + r, fill="#ffe9a0", width=0)
        self.szikrak.append([i, random.uniform(-0.6, 0.6) * szor, random.uniform(-1.8, -0.6) * szor, 0, random.randint(35, 60)])

    def anim(self):
        c, t = self.sc, self.t
        hx, hy = self.hx, self.hy
        for i in random.sample(self.csillagok, 4):
            c.itemconfigure(i, fill=random.choice(("#cfc6ff", "#6e66a0", "#ffffff", "#9d94d6")))
        for glow, test, lang, x, y, ph in self.gyertyak:
            yy = y + 4 * math.sin(t * 1.3 + ph)
            w = 2.5 + random.random() * 1.2
            c.coords(test, x - 3, yy, x + 3, yy + 18)
            c.coords(lang, x - w, yy - 10, x + w, yy - 1)
            c.coords(glow, x - 12, yy - 18, x + 12, yy + 6)
        for n, k in enumerate(self.korok):
            f = (t * 0.35 + n / len(self.korok)) % 1
            r = 45 + f * 190
            c.coords(k, hx - r, hy - r * 0.55, hx + r, hy + r * 0.55)
            c.itemconfigure(k, outline=mix("#ffe28a", self.EG, f))
        c.coords(self.kup, *self.suveg_kup(7 * math.sin(t * 0.8)))
        beszel = any(s <= t < s + 1.8 for s, _ in self.uzenetek)
        nyit = 5 * abs(math.sin(t * 9)) if beszel else 0
        c.coords(self.szaj, hx - 22, hy + 10, hx, hy + 13 + nyit, hx + 22, hy + 8)
        if random.random() < 0.7:
            a = random.uniform(0, 6.28)
            self.szikra(hx + math.cos(a) * random.uniform(40, 95), hy - 20 + math.sin(a) * random.uniform(20, 60))
        for s in self.szikrak[:]:
            s[3] += 1
            c.move(s[0], s[1], s[2])
            c.itemconfigure(s[0], fill=mix("#ffe9a0", self.EG, s[3] / s[4]))
            if s[3] >= s[4]:
                c.delete(s[0])
                self.szikrak.remove(s)
        aktiv = [u for u in self.uzenetek if u[0] <= t]
        if aktiv:
            kezd, szoveg = aktiv[-1]
            c.itemconfigure(self.suttog, text=szoveg, fill=mix(self.EG, "#f3e2b5", (t - kezd) / 1.2))
        if self.hazak_kesz < 4 and t >= self.hazak_ido[self.hazak_kesz]:
            self.haz_cimer(self.hazak_kesz)
            self.hazak_kesz += 1
        self.t = time.time() - self.start
        self.anim_id = self.root.after(50, self.anim)

    def haz_cimer(self, i):
        c, W, H = self.sc, self.W, self.H
        haz = list(HAZ_INFO)[i]
        info = HAZ_INFO[haz]
        x, y0 = W * (i + 0.5) / 4, H - 190
        tag = f"haz{i}"
        kep = os.path.join(MAPPA, "kepek", HAZ_FAJL[haz] + ".png")
        if os.path.exists(kep):
            try:                                  # saját kép, ha van (kepek/griffendel.png …)
                from PIL import Image, ImageTk
                im = Image.open(kep)
                im.thumbnail((115, 135))
                ph = ImageTk.PhotoImage(im)
                self.kepek.append(ph)
                c.create_image(x, y0 + 62, image=ph, tags=tag)
            except Exception:
                kep = None
        if not os.path.exists(kep or ""):
            jobb = [(x, y0), (x + 50, y0), (x + 50, y0 + 62)]
            for k in range(1, 11):
                u = k / 10
                jobb.append(((1 - u) ** 2 * (x + 50) + 2 * (1 - u) * u * (x + 50) + u * u * x,
                             (1 - u) ** 2 * (y0 + 62) + 2 * (1 - u) * u * (y0 + 110) + u * u * (y0 + 125)))
            bal = [(2 * x - px, py) for px, py in reversed(jobb[1:-1])]
            pont = jobb + bal
            c.create_polygon(pont, fill=info["masodik"], outline=ARANY, width=3, tags=tag)
            belso = [(x + (px - x) * 0.82, y0 + 8 + (py - y0) * 0.85) for px, py in pont]
            c.create_polygon(belso, fill=HAZAK[haz], outline="", tags=tag)
            c.create_text(x, y0 + 55, text=info["betu"], font=("Z003", 48), fill=info["masodik"], tags=tag)
        c.create_text(x, y0 + 145, text=haz, font=("URW Bookman", 14, "bold"), fill="#f3e2b5", tags=tag)
        for _ in range(25):
            self.szikra(x + random.uniform(-40, 40), y0 + random.uniform(20, 110), 1.6)
        c.tag_bind(tag, "<Enter>", lambda e, i=i: self.tipp(i))
        c.tag_bind(tag, "<Leave>", lambda e: self.sc.delete("tipp"))
        c.tag_bind(tag, "<Button-1>", lambda e, h=haz: self.hazba(h))
        c.tag_bind(tag, "<Enter>", lambda e: c.configure(cursor="hand2"), add="+")
        c.tag_bind(tag, "<Leave>", lambda e: c.configure(cursor=""), add="+")

    def tipp(self, i):
        """Apró könyvlap a ház előnyeivel."""
        c, W = self.sc, self.W
        haz = list(HAZ_INFO)[i]
        info = HAZ_INFO[haz]
        sz, m = 280, 175
        x = min(max(W * (i + 0.5) / 4 - sz / 2, 8), W - sz - 8)
        y = self.H - 200 - m
        c.delete("tipp")
        c.create_rectangle(x + 4, y + 4, x + sz + 4, y + m + 4, fill="#000000", stipple="gray50", width=0, tags="tipp")
        c.create_rectangle(x, y, x + sz, y + m, fill=PAPIR, outline=ARANY, width=3, tags="tipp")
        c.create_text(x + sz / 2, y + 16, text=haz, font=("URW Bookman", 13, "bold"), fill=HAZAK[haz], tags="tipp")
        c.create_text(x + sz / 2, y + 34, text=f"Fókuszfa: {info['fa']}", font=("P052", 10, "italic"), fill=TINTA2, tags="tipp")
        c.create_text(x + 10, y + 50, anchor="nw", width=sz - 20, fill=TINTA, font=("P052", 11),
                      text="\n".join("✦ " + e for e in info["elony"]), tags="tipp")
        c.tag_raise("tipp")
        c.create_text(x + sz / 2, y + m - 12, text="Kattints, ha ide tartozol!", font=("P052", 9, "italic"),
                      fill=TINTA2, tags="tipp")

    def hazba(self, haz):
        self.hang("fokusz_kesz")
        A = self.A
        A["haz"] = haz
        self.hat(HAZ_INFO[haz]["kezdo"])
        A["diak"] = dict(KEZDO_DIAK[haz])
        A["diak"][ELLENSEG] = -30
        for t in aktiv_tanarok(1):
            A["tanar"][t] = 40 if t == HAZVEZETO[haz] else 10
        A["elozo"] = dict(A["s"])
        self.log(f"A Süveg felkiáltott: „{haz.upper()}!” Az asztalodnál ujjonganak. "
                 f"Házvezető tanárod: {HAZVEZETO[haz]}. Előnyeid: {'; '.join(HAZ_INFO[haz]['elony'])}.")
        self.ment()
        self.fo()

    # --- 3. FŐ KÉPERNYŐ ---
    def fo(self):
        A = self.A
        if datum(A["kor"])[0] >= 3 and not A.get("valaszthato"):
            return self.targyvalasztas(self.fo)
        if datum(A["kor"])[0] >= 6 and not A.get("ravasz"):
            return self.ravasz_valasztas(self.fo)
        self.torol()
        ev, dszov, k = datum(A["kor"])
        ido = idoszak(k)
        ids = {f["id"] for f in self.fa()}
        F = A["fokusz"]
        F["kesz"] = [x for x in F["kesz"] if x in ids]
        F2 = A["fokusz2"]
        if F2["fut"] and not any(f["id"] == F2["fut"] for f in KOZOS_FA):
            F2["fut"] = None
        if F["fut"] not in ids:
            F["fut"] = None
        if A["esemeny_kor"] != A["kor"]:          # körönként egy esemény
            A["esemeny_kor"] = A["kor"]
            A["esemeny"] = self.uj_esemeny()
            self.ment()
        if A["esemeny"] and getattr(self, "_utolso_esem", None) != A["kor"]:
            self._utolso_esem = A["kor"]
            self.root.after(250, lambda: self.hang("esemeny"))
        self.esemeny = A["esemeny"]
        self.root.after_idle(self.eremek_ellenoriz)
        self.root.after_idle(self.kihivas_ellenoriz)

        self.fejlec_rajz()

        # csíkok + változás az előző körhöz képest
        cs = tk.Frame(self.lap, bg=PAPIR)
        cs.pack(fill="x")
        for i, (kk, nev) in enumerate(NEV_CSIK.items()):
            f = tk.Frame(cs, bg=PAPIR)
            f.grid(row=i // 3, column=i % 3, sticky="we", padx=8, pady=1)
            cs.columnconfigure(i % 3, weight=1)
            sf = tk.Frame(f, bg=PAPIR)
            sf.pack(anchor="w")
            self.cimke(sf, f"{nev}: {A['s'][kk]}", KIS).pack(side="left")
            d = A["s"][kk] - A["elozo"].get(kk, A["s"][kk])
            if d:
                self.cimke(sf, f"  {'▲ +' if d > 0 else '▼ '}{d}", ("P052", 11, "bold"),
                           ZOLD2 if d > 0 else VOROS).pack(side="left")
            c = tk.Canvas(f, height=9, bg=PAPIR2, highlightthickness=0, width=230)
            c.pack(fill="x")
            c.create_rectangle(0, 0, 2.3 * A["s"][kk], 9, fill=ARANY, width=0)
        # 6. hely: pénz, VP, akciók
        f = tk.Frame(cs, bg=PAPIR)
        f.grid(row=1, column=2, sticky="we", padx=8)
        self.cimke(f, f"✦ {A['vp']} VP    ● {A['penz']['erszeny']} G  (széf: {A['penz']['szef']} G)",
                   ("URW Bookman", 11, "bold"), ARANY).pack(anchor="w")
        self.cimke(f, f"Akciók ebben a körben: {A['akcio']}/{AKCIO_KOR + A['akcio_plusz']}", ("P052", 11, "bold"),
                   VOROS if A["akcio"] == 0 else TINTA).pack(anchor="w")

        # fülek
        fs = tk.Frame(self.lap, bg=PAPIR)
        fs.pack(fill="x", pady=(6, 0))
        for kk, t in [("naplo", "Napló"), ("varazs", "Varázslatok"), ("fa", "Fókuszfa"),
                      ("kapcs", "Kapcsolatok"), ("tev", "Tevékenység"), ("kviddics", "Kviddics"),
                      ("bizi", "Bizonyítvány"), ("bolt", "Abszol út"), ("mentes", "Mentés")]:
            akt = self.ful == kk
            cim = t + (" ⚡" if kk == "naplo" and self.esemeny else "")
            self.gomb(fs, cim, lambda kk=kk: self.ful_valt(kk), bg=ARANY if akt else PAPIR2,
                      fg="white" if akt else TINTA, font=("URW Bookman", 9, "bold"), padx=3).pack(side="left", padx=1)

        # nagy gomb alul
        self.gomb(self.lap, "Következő 2 hét  ➜" if not self.esemeny else "Előbb dönts az eseményről (Napló fül)!",
                  self.kovetkezo, bg=VOROS, fg="#f3e2b5", font=("URW Bookman", 16, "bold"), pady=6,
                  state="disabled" if self.esemeny else "normal").pack(side="bottom", fill="x", pady=(6, 0))

        self.panel = tk.Frame(self.lap, bg=PAPIR, highlightthickness=1, highlightbackground=TINTA2)
        self.panel.pack(fill="both", expand=True, pady=4)
        {"naplo": self.p_naplo, "varazs": self.p_varazs, "fa": self.p_fa, "kapcs": self.p_kapcs,
         "tev": self.p_tev, "bolt": self.p_bolt, "mentes": self.p_mentes, "kviddics": self.p_kviddics,
         "bizi": self.p_bizi}[self.ful]()

    def ful_valt(self, k):
        self.ful = k
        self.fo()

    def akcio(self, fn):
        """Egy akció elhasználása (körönként 2 van)."""
        if self.A["akcio"] <= 0:
            messagebox.showinfo("Nincs több akció", "Ebben a körben elfogytak az akcióid.\n"
                                                    "Kattints a „Következő 2 hét” gombra!")
            return
        self.A["akcio"] -= 1
        fn()
        self.ment()
        self.fo()

    # Napló + esemény
    def p_naplo(self):
        p = self.panel
        if self.A.get("kihivas"):
            k = self.A["kihivas"]
            van, cel = self.kihivas_allas()
            sav = tk.Frame(p, bg="#2f5a2a" if k["kesz"] else TINTA, padx=8, pady=3)
            sav.pack(fill="x", padx=8, pady=(6, 0))
            tk.Label(sav, text=("✔ KIHÍVÁS TELJESÍTVE: " if k["kesz"] else "✦ Mai kihívás: ") + k["sz"] +
                     ("" if k["kesz"] else f"   ({min(van, cel)}/{cel})   Jutalom: +2 VP, +3 Boldogság, +10 házpont"),
                     font=("P052", 10, "bold"), fg="#f3e2b5", bg=sav["bg"]).pack(anchor="w")
        if self.esemeny:
            kartya = tk.Frame(p, bg=PAPIR2, padx=8, pady=6, highlightthickness=2, highlightbackground=TINTA2)
            kartya.pack(fill="x", padx=8, pady=6)
            self.esemeny_kep(kartya, self.esemeny["sz"]).pack(side="left", padx=(0, 8), anchor="n")
            e = tk.Frame(kartya, bg=PAPIR2)
            e.pack(side="left", fill="x", expand=True)
            self.cimke(e, "⚡ Esemény", FEJ, VOROS).pack(anchor="w")
            self.cimke(e, self.esemeny["sz"], SZOV, wraplength=650, justify="left").pack(anchor="w")
            s = tk.Frame(e, bg=PAPIR2)
            s.pack(fill="x", pady=4)
            for i, (v, h, felt) in enumerate(self.esemeny["v"]):
                ok, miert = self.felt_ok(felt)
                sz = f"{v}\n({hat_szoveg(self.esem_hatas(h))})" + ("" if ok else f"\n[{miert}]")
                self.gomb(s, sz, lambda i=i: self.valasz(i), bg=PAPIR, font=("P052", 10), wraplength=160,
                          state="normal" if ok else "disabled").pack(side="left", expand=True, fill="both", padx=2)
        keret = tk.Frame(p, bg=PAPIR)
        keret.pack(fill="both", expand=True)
        t = tk.Text(keret, font=KIS, bg=PAPIR, fg=TINTA, relief="flat", wrap="word", height=8, padx=8)
        sb = tk.Scrollbar(keret, orient="vertical", command=t.yview, width=18, bg=PAPIR2, troughcolor=PAPIR)
        t.configure(yscrollcommand=sb.set)
        t.tag_configure("d", font=("URW Bookman", 10, "bold"), foreground=TINTA2)
        for d, sz in self.A["naplo"]:
            t.insert("end", d + "\n", "d")
            t.insert("end", sz + "\n\n")
        t.configure(state="disabled")
        sb.pack(side="right", fill="y")
        t.pack(fill="both", expand=True)

    def valasz(self, i):
        v, h, felt = self.esemeny["v"][i]
        if not self.felt_ok(felt)[0]:
            return
        h = dict(self.esem_hatas(h))
        extra = ""
        if "esely" in h:
            siker = random.random() * 100 < h["esely"]
            resz = h["jo"] if siker else h["rossz"]
            h = {k: vv for k, vv in h.items() if k not in ("esely", "jo", "rossz")}
            for k, vv in resz.items():
                h[k] = vv if isinstance(vv, str) else h.get(k, 0) + vv
            extra = " ✔ Sikerült!" if siker else " ✖ Nem jött össze…"
            self.hang("jo" if siker else "hiba")
        parbaj = h.pop("parbaj", None)
        verseny = h.pop("parbajverseny", None)
        iskolakozi = h.pop("iskolakozi", None)
        rajta = h.pop("rajtautes", None)
        if "nyom" in h or "vadol" in h:
            extra += self.rejtely_valasz(h)
        self.hat(h)
        self.log(f"{self.esemeny['sz']} → {v}.{extra}" + (f" ({hat_szoveg(h)})" if h else ""))
        self.A["esemeny"] = None
        self.ment()
        if parbaj:
            self.parbaj_indit(parbaj)
        elif verseny:
            self.parbaj_verseny(1)
        elif iskolakozi:
            self.iskolakozi(iskolakozi)
        elif rajta:
            self.rajtautes(rajta)
        else:
            self.fo()

    # Varázslatok
    def p_varazs(self):
        p = self.gorgeto()
        latin = " A latintudásod miatt minden varázslat 1 VP-vel olcsóbb!" if self.A["nyelv"].get("Latin", 0) >= 50 else ""
        self.cimke(p, "Varázspontokért (VP) új varázslatokat tanulhatsz. Néhány eseménynél szükség lesz rájuk!" + latin,
                   KIS_D, TINTA2, wraplength=740, justify="left").pack(anchor="w", padx=8, pady=4)
        self.gomb(p, "⚔  Gyakorló párbaj egy diákkal (1 akció)", lambda: self.akcio_jatek(lambda: self.parbaj_indit(
            random.choice([n for n, (h, e) in DIAKOK.items() if e <= self.ev()]))), bg=VOROS, fg="#f3e2b5",
            font=FEJ2, state="disabled" if self.A["akcio"] <= 0 else "normal").pack(anchor="w", padx=8, pady=2)
        evm = self.ev()
        for ev in range(1, 8):
            lista = [v for v in VARAZSLATOK if v["ev"] == ev]
            if ev > evm + 1:
                break
            if ev > evm:
                self.szakasz(p, f"{ev}. évfolyam varázslatai – jövőre nyílnak meg", "")
                self.cimke(p, "  " + ", ".join(v["nev"] for v in lista) + " …", KIS_D, TINTA2,
                           wraplength=740, justify="left").pack(anchor="w", padx=10)
                break
            self.szakasz(p, f"{ev}. évfolyam varázslatai")
            racs = tk.Frame(p, bg=PAPIR)
            racs.pack(fill="x", padx=6)
            self.varazs_racs(racs, lista)

    def varazs_racs(self, racs, lista):
        for i, v in enumerate(lista):
            megvan = v["id"] in self.A["varazs"]
            k = tk.Frame(racs, bg=ARANY if megvan else PAPIR2, padx=6, pady=4,
                         highlightthickness=1, highlightbackground=TINTA2)
            k.grid(row=i // 3, column=i % 3, sticky="nsew", padx=3, pady=3)
            racs.columnconfigure(i % 3, weight=1, uniform="v")
            self.cimke(k, v["nev"], ("URW Bookman", 11, "bold")).pack(anchor="w")
            self.cimke(k, v["kat"], ("P052", 10, "italic"), TINTA2).pack(anchor="w")
            self.cimke(k, v["leiras"], ("P052", 10), wraplength=220, justify="left").pack(anchor="w")
            if v["id"] in PARBAJ_TIP:
                tip, ero = PARBAJ_TIP[v["id"]]
                self.cimke(k, f"Párbajban: {TIP_NEV[tip]}" + (f", erő {ero}" if ero else ""), ("P052", 9, "bold"),
                           VOROS).pack(anchor="w")
            if megvan:
                self.cimke(k, "✔ Megtanultad", ("P052", 10, "bold")).pack(anchor="w")
            else:
                self.gomb(k, f"Megtanulom ({self.ar(v)} VP)", lambda v=v: self.tanul(v), bg=TINTA, fg=PAPIR,
                          font=("P052", 10), state="normal" if self.A["vp"] >= self.ar(v) else "disabled").pack(anchor="w")

    def tanul(self, v):
        if self.A["vp"] < self.ar(v) or v["ev"] > self.ev():
            return
        self.A["vp"] -= self.ar(v)
        self.A["varazs"].append(v["id"])
        self.hang("varazs_tanul")
        self.hat({"varazs": 3})
        self.log(f"Megtanultad: {v['nev']} ({v['kat']}). +3 Varázserő")
        self.ment()
        self.fo()

    # Fókuszfa
    def f_F(self, f):
        return self.A["fokusz2"] if f["id"].startswith("k") else self.A["fokusz"]

    def f_allapot(self, f):
        F = self.f_F(f)
        if f["id"] in F["kesz"]:
            return "kesz"
        if F["fut"] == f["id"]:
            return "fut"
        if f["ev"] > self.ev():
            return "jovo"
        if f.get("kizar") and (f["kizar"] in F["kesz"] or F["fut"] == f["kizar"]):
            return "tilt"
        if not all(e in F["kesz"] for e in f["elo"]):
            return "zart"
        return "elerheto"

    def p_fa(self):
        p = self.panel
        mod = getattr(self, "fa_mod", "haz")
        haz = mod == "haz"
        teljes = self.fa() if haz else KOZOS_FA
        F = self.A["fokusz"] if haz else self.A["fokusz2"]
        fs = tk.Frame(p, bg=PAPIR)
        fs.pack(fill="x", padx=6, pady=2)
        for m, t in (("haz", f"Házad fája: {HAZ_INFO[self.A['haz']]['fa']}"), ("kozos", "Közös fa (minden diáknak)")):
            self.gomb(fs, t, lambda m=m: (setattr(self, "fa_mod", m), self.fo()), font=("URW Bookman", 10, "bold"),
                      bg=ARANY if m == mod else PAPIR2, fg="white" if m == mod else TINTA).pack(side="left", padx=2)
        if F["fut"]:
            fut = next(f for f in teljes if f["id"] == F["fut"])
            info = f"Most fut: {fut['nev']} – még {F['hatra']} kör."
        else:
            info = "Válassz egy fókuszt!"
        self.cimke(p, f"{info}  Mindkét fában fut egyszerre egy-egy fókusz. Elindítani VP-be kerül "
                      f"(neked {self.A['vp']} VP-d van). Minden évben új sor nyílik!", KIS_D, TINTA2,
                   wraplength=760, justify="left").pack(anchor="w", padx=8)
        c = tk.Canvas(p, bg=PAPIR, highlightthickness=0, width=760, height=400,
                      scrollregion=(0, 0, 790, 100 + max(f["y"] for f in teljes if f["ev"] <= self.ev() + 1)))
        sb = tk.Scrollbar(p, orient="vertical", command=c.yview, width=18, bg=PAPIR2, troughcolor=PAPIR)
        c.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        c.pack(fill="both", expand=True)
        self.kerek(c)
        FA = [f for f in teljes if f["ev"] <= self.ev() + 1]   # jövőre nyíló sor: ???
        if not haz:
            for i, ag in enumerate(KOZOS_AGAK):
                c.create_text(10 + i * 190 + F_SZ / 2, 18, text=ag, font=("URW Bookman", 12, "bold"), fill=VOROS)
        for f in FA:
            for e in f["elo"]:
                q = next(x for x in FA if x["id"] == e)
                c.create_line(q["x"] + F_SZ / 2, q["y"] + F_M, f["x"] + F_SZ / 2, f["y"], fill=TINTA2, width=2)
        if self.ev() >= 2 and haz:
            c.create_text(192, 360, text="⚡", fill=VOROS, font=FEJ)
        szinek = {"jovo": ("#d8c79c", "#a08f6a"), "kesz": (ZOLD, "white"), "fut": (ARANY, "white"), "elerheto": ("#f4e7c0", TINTA),
                  "zart": (PAPIR2, "#9a8660"), "tilt": ("#cbb789", "#a08f6a")}
        for f in FA:
            a = self.f_allapot(f)
            hatter, betu = szinek[a]
            tag = "f_" + f["id"]
            if a == "jovo":
                c.create_rectangle(f["x"], f["y"], f["x"] + F_SZ, f["y"] + F_M, fill=hatter,
                                   outline="#a08f6a", width=2, dash=(4, 3))
                c.create_text(f["x"] + F_SZ / 2, f["y"] + F_M / 2, text=f"? ? ?\n{f['ev']}. évben nyílik meg",
                              fill=betu, font=("P052", 10, "italic"), justify="center")
                continue
            c.create_rectangle(f["x"], f["y"], f["x"] + F_SZ, f["y"] + F_M, fill=hatter,
                               outline=TINTA2, width=2, tags=tag)
            nev = f["nev"] + (" ✔" if a == "kesz" else "") + (" ✖" if a == "tilt" else "")
            c.create_text(f["x"] + F_SZ / 2, f["y"] + 17, text=nev, fill=betu,
                          font=("URW Bookman", 10, "bold"), width=F_SZ - 6, tags=tag)
            c.create_text(f["x"] + F_SZ / 2, f["y"] + 38, text=f"Ára: {f['ar']} VP · {self.f_kor(f)} kör",
                          fill=VOROS if a == "elerheto" and self.A["vp"] < f["ar"] else betu,
                          font=("P052", 9, "bold"), width=F_SZ - 6, tags=tag)
            c.create_text(f["x"] + F_SZ / 2, f["y"] + 55, text=hat_szoveg(f['hatas']),
                          fill=betu, font=("P052", 8), width=F_SZ - 6, tags=tag)
            c.tag_bind(tag, "<Button-1>", lambda _e, f=f: self.fokusz_valaszt(f))

    def fokusz_valaszt(self, f):
        F = self.f_F(f)
        if F["fut"] or self.f_allapot(f) != "elerheto":
            return
        if self.A["vp"] < f["ar"]:
            messagebox.showinfo("Kevés VP", f"Ehhez a fókuszhoz {f['ar']} VP kell, neked csak {self.A['vp']} van.")
            return
        self.A["vp"] -= f["ar"]
        self.hang("fokusz_indit")
        F["fut"], F["hatra"] = f["id"], self.f_kor(f)
        self.log(f"Új fókusz: {f['nev']} ({self.f_kor(f)} kör, -{f['ar']} VP).")
        self.ment()
        self.fo()

    # Kapcsolatok
    def p_kapcs(self):
        p = self.gorgeto()
        A = self.A
        nincs = A["akcio"] <= 0
        all_ = "disabled" if nincs else "normal"
        diakok = sorted(A["diak"].items(), key=lambda x: -x[1])
        barat = [(n, v) for n, v in diakok if v >= 20]
        rival = [(n, v) for n, v in diakok if v <= -20]
        ismer = [(n, v) for n, v in diakok if -20 < v < 20]

        def sor(szulo, nev, pont, gombok, szin):
            r = tk.Frame(szulo, bg=PAPIR)
            r.pack(fill="x", padx=12, pady=1)
            haz = DIAKOK.get(nev, ("?", 1))[0]
            tk.Label(r, text="  ", bg=HAZAK.get(haz, TINTA2)).pack(side="left")
            self.cimke(r, f" {nev}", ("URW Bookman", 11, "bold"), width=22, anchor="w").pack(side="left")
            self.csik(r, abs(pont), szel=110, szin=szin).pack(side="left", padx=4)
            self.cimke(r, f"{pont:+d}", KIS, width=5).pack(side="left")
            for t, fn in gombok:
                self.gomb(r, t, fn, font=("P052", 10), state=all_).pack(side="left", padx=2)

        self.szakasz(p, "Barátok", "20 pont felett barát, 60 felett legjobb barát (minden kör végén +1 Boldogság).")
        if not barat:
            self.cimke(p, "Még nincsenek barátaid. Tölts időt az ismerőseiddel!", KIS_D, TINTA2).pack(anchor="w", padx=14)
        for n, v in barat:
            sor(p, n + (" ★" if v >= 60 else ""), v, [("Időt töltök vele", lambda n=n: self.akcio(lambda: self.egyutt(n)))], ZOLD)
        self.szakasz(p, "Riválisok", "-20 pont alatt rivális. Néha keresztbe tesznek neked…")
        if not rival:
            self.cimke(p, "Nincs riválisod. Egyelőre…", KIS_D, TINTA2).pack(anchor="w", padx=14)
        for n, v in rival:
            sor(p, n, v, [("Kibékülni próbálok", lambda n=n: self.akcio(lambda: self.bekul(n))),
                          ("Megtréfálom", lambda n=n: self.akcio(lambda: self.trefa(n))),
                          ("⚔ Párbaj", lambda n=n: self.akcio_jatek(lambda: self.parbaj_indit(n)))], VOROS)
        self.szakasz(p, "Ismerősök")
        for n, v in ismer:
            sor(p, n, v, [("Időt töltök vele", lambda n=n: self.akcio(lambda: self.egyutt(n)))], ARANY)
        self.gomb(p, "Új ismeretséget keresek (1 akció)", lambda: self.akcio(self.ismerkedes),
                  font=("P052", 11), state=all_).pack(anchor="w", padx=14, pady=4)

        self.szakasz(p, "Professzorok", f"A házvezető tanárod (★) sokkal több ponttal indul. "
                                        f"{KULON_ORA} pont felett külön órára is mehetsz hozzá.")
        ev = self.ev()
        for t in aktiv_tanarok(ev):
            A["tanar"].setdefault(t, 40 if t == HAZVEZETO[A["haz"]] else 10)
            pont = A["tanar"][t]
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=12, pady=1)
            hv = " ★" if t == HAZVEZETO[A["haz"]] else ""
            self.cimke(r, f"{t}{hv}", ("URW Bookman", 11, "bold"), width=22, anchor="w").pack(side="left")
            self.cimke(r, targy(t, ev), ("P052", 9, "italic"), TINTA2, width=24, anchor="w").pack(side="left")
            self.csik(r, pont, szel=90, szin=ZOLD if pont >= KULON_ORA else ARANY).pack(side="left", padx=4)
            self.cimke(r, str(pont), KIS, width=4).pack(side="left")
            self.gomb(r, "Beszélgetek", lambda t=t: self.akcio(lambda: self.beszel(t)),
                      font=("P052", 10), state=all_).pack(side="left", padx=2)
            self.gomb(r, "Külön óra", lambda t=t: self.akcio(lambda: self.kulon(t)), font=("P052", 10),
                      state="normal" if pont >= KULON_ORA and not nincs else "disabled").pack(side="left", padx=2)

    def egyutt(self, n):
        self.szamol("egyutt")
        d = random.randint(5, 10)
        self.hat({"@" + n: d, "boldog": 2})
        self.log(f"Időt töltöttél vele: {n}. (+{d} kapcsolat, +2 Boldogság)")

    def bekul(self, n):
        if random.random() < 0.5:
            self.hat({"@" + n: 15, "boldog": 3})
            self.log(f"Kibékültél egy kicsit vele: {n}. (+15 kapcsolat)")
        else:
            self.hat({"@" + n: -5, "boldog": -2})
            self.log(f"{n} kinevetett, amikor ki akartál békülni. (-5 kapcsolat)")

    def trefa(self, n):
        self.hat({"@" + n: -6, "boldog": 4, "hirnev": 2})
        self.log(f"Megtréfáltad: {n}. Az egész ház nevetett! (+4 Boldogság, +2 Hírnév)")

    def ismerkedes(self):
        A = self.A
        ev = self.ev()
        uj = [n for n, (h, e) in DIAKOK.items() if n not in A["diak"] and e <= ev]
        if not uj:
            self.log("Már mindenkit ismersz a környéken.")
            return
        n = random.choice(uj)
        haz = DIAKOK[n][0]
        p = random.randint(0, 12)
        if ELLENSEGES_HAZ.get(A["haz"]) == haz or (A["haz"] == "Mardekár" and n in HARRY_TRIO):
            p = -random.randint(15, 30)
        elif haz == "Mardekár" and random.random() < 0.4:
            p = -random.randint(10, 20)
        A["diak"][n] = p
        self.log(f"Megismerkedtél vele: {n} ({haz}). " + ("Úgy tűnik, nem kedvel…" if p < 0 else "Kedvesnek tűnik!"))

    def beszel(self, t):
        d = random.randint(4, 8)
        h = {"#" + t: d}
        if t in GONOSZ:
            h["boldog"] = -3
        self.hat(h)
        self.log(f"Beszélgettél vele: {t}. ({hat_szoveg(h)})")

    def kulon(self, t):
        h = dict(KULON_HATAS[targy(t, self.ev())])
        h["#" + t] = 2
        self.hat(h)
        self.log(f"Külön óra: {t} ({targy(t, self.ev())}). ({hat_szoveg(h)})")

    # Tevékenység: munka, nyelvek, kviddics
    def p_tev(self):
        p = self.gorgeto()
        A = self.A
        nincs = A["akcio"] <= 0
        ev = self.ev()
        self.kalandok_szakasz(p)
        # munka
        osz = " A Roxforti Ösztöndíjprogram fizeti a tanszereidet " \
              f"{OSZTONDIJ_EV}. évig – utána neked kell!" if A["osztondij"] else ""
        self.szakasz(p, "Munka – pénzszerzés", f"Minden munka 1 akció. Minden szeptemberben {TANSZER_AR} G a tanszerek ára.{osz}")
        for mid, nev, h, felt in MUNKAK:
            ok, miert = self.felt_ok(felt)
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=12, pady=1)
            self.gomb(r, nev, lambda m=(mid, nev, h): self.akcio(lambda: self.dolgozik(*m)), font=("P052", 11),
                      width=38, anchor="w", state="normal" if ok and not nincs else "disabled").pack(side="left")
            self.cimke(r, f"  {hat_szoveg(h)}" + (f"   [{miert}]" if not ok else ""), KIS, TINTA2).pack(side="left")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12, pady=(4, 1))
        ok = A["s"]["okos"] >= 50
        self.gomb(r, f"Könyvírás: írok egy fejezetet ({A['konyv']}/5)", lambda: self.akcio(self.ir),
                  font=("P052", 11), width=38, anchor="w",
                  state="normal" if ok and not nincs else "disabled").pack(side="left")
        self.cimke(r, "  5 fejezet = kész könyv: +20 G, +10 Hírnév" + ("" if ok else "   [kell: Okosság 50]"),
                   KIS, TINTA2).pack(side="left")
        if A["konyvek"]:
            self.cimke(p, f"Eddig megjelent könyveid: {A['konyvek']}", KIS_D, TINTA2).pack(anchor="w", padx=14)

        # nyelvek
        self.szakasz(p, "Nyelvtanulás", "Tanulás = 1 akció. 50 ponttól jól beszélsz (eseményeknél jól jön!), "
                                        "100 = folyékony. Latin 50 felett minden varázslat 1 VP-vel olcsóbb.")
        for ny in NYELVEK:
            v = A["nyelv"].get(ny, 0)
            szint = "anyanyelvi/folyékony" if v >= 100 else "jó" if v >= 50 else "alap" if v >= 20 else "kezdő"
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=12, pady=1)
            self.cimke(r, ny, ("URW Bookman", 11, "bold"), width=9, anchor="w").pack(side="left")
            self.csik(r, v, szel=200, szin=ZOLD if v >= 50 else ARANY).pack(side="left", padx=4)
            self.cimke(r, f"{v}/100 ({szint})", KIS, width=22, anchor="w").pack(side="left")
            haszon = tk.Frame(p, bg=PAPIR)
            haszon.pack(fill="x", padx=12)
            self.cimke(haszon, f"     Haszna (50 ponttól): {NYELV_HASZON[ny]}" + ("  ✔ AKTÍV" if v >= 50 else ""),
                       ("P052", 9, "italic"), ZOLD2 if v >= 50 else TINTA2).pack(anchor="w")
            self.gomb(r, "Tanulok", lambda ny=ny: self.akcio(lambda: self.nyelv_tanul(ny)), font=("P052", 10),
                      state="normal" if v < 100 and not nincs else "disabled").pack(side="left")


    def dolgozik(self, mid, nev, h):
        self.hang("penz")
        self.szamol("munka")
        h = dict(h)
        if self.A["nyelv"].get("Spanyol", 0) >= 50:
            h["g"] = h.get("g", 0) + 1
        self.hat(h)
        szoveg = f"Munka: {nev} ({hat_szoveg(h)})"
        if mid == "bajital" and random.random() < 0.25:
            b = {"g": -4, "hirnev": -6, "#Perselus Piton": -8}
            self.hat(b)
            szoveg += f" – DE rajtakaptak! ({hat_szoveg(b)})"
        self.log(szoveg)

    def ir(self):
        A = self.A
        A["konyv"] += 1
        self.hat({"okos": 1, "boldog": -1})
        if A["konyv"] >= 5:
            A["konyv"] = 0
            A["konyvek"] += 1
            self.hat({"g": 30 if self.A["nyelv"].get("Francia", 0) >= 50 else 20, "hirnev": 10, "hp": 20})
            self.log("✦ Megjelent a könyved a Czikornyai és Patzánál! (+20 G, +10 Hírnév)")
        else:
            self.log(f"Megírtál egy fejezetet a könyvedből ({A['konyv']}/5).")

    def nyelv_tanul(self, ny):
        self.szamol("nyelv")
        A = self.A
        elotte = A["nyelv"].get(ny, 0)
        d = 5 + A["s"]["okos"] // 25
        if ny == "Kínai":
            d = max(2, d // 2)
        uj = min(100, elotte + d)
        A["nyelv"][ny] = uj
        sz = f"Nyelvet tanultál: {ny} ({elotte} → {uj})."
        if elotte < 50 <= uj:
            self.hat({"okos": 3, "hirnev": 3})
            sz += " Már jól beszéled! (+3 Okosság, +3 Hírnév)"
        if elotte < 100 <= uj:
            A["szamlalo"]["nyelv100"] = A["szamlalo"].get("nyelv100", 0) + 1
            self.hat({"hirnev": 5})
            sz += " Folyékonyan beszéled! (+5 Hírnév)"
        self.log(sz)

    def tartalek(self):
        self.A["kviddics"]["szerep"] = "Tartalék"
        self.log("Beálltál tartaléknak a házad kviddicscsapatába.")
        self.ment()
        self.fo()

    def edzes(self):
        self.szamol("edzes")
        van_sepru = any(t in self.A["szoba"] for t in ("comet", "nimbus"))
        h = {"kv": 4 + (2 if van_sepru else 0), "egeszseg": 2, "boldog": 1}
        self.hat(h)
        self.log(f"Kviddicsedzés. ({hat_szoveg(h)})")

    def probajatek(self, poz):
        A = self.A
        kv = A["kviddics"]
        esely = 0.2 + kv["ugyes"] / 120 + A["s"]["egeszseg"] / 500
        if random.random() < esely:
            kv["szerep"] = poz
            self.hat({"hirnev": 5, "boldog": 5})
            self.log(f"Sikeres próbajáték! Mostantól {poz} vagy a csapatban! (+5 Hírnév, +5 Boldogság)")
        else:
            self.hat({"kv": 3, "boldog": -3})
            self.log(f"A próbajáték ({poz}) most nem sikerült. Edzz még! (Esély volt: {round(esely * 100)}%)")

    # Abszol út + Gringotts + szoba
    def p_bolt(self):
        p = self.gorgeto()
        A = self.A
        ido = self.ido()
        pz = A["penz"]
        self.szakasz(p, "Gringotts Varázslóbank", "Pénzt csak szünetben vagy nyáron vehetsz ki/tehetsz be – "
                                                  "akkor juthatsz el Londonba.")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12)
        self.cimke(r, f"Erszény: {pz['erszeny']} G     Széf: {pz['szef']} G   ", FEJ2).pack(side="left")
        szunet = ido != "tan"
        for t, d in (("Kiveszek 5 G", 5), ("Beteszek 5 G", -5)):
            ok = szunet and (pz["szef"] >= d if d > 0 else pz["erszeny"] >= -d)
            self.gomb(r, t, lambda d=d: self.bank(d), font=("P052", 10),
                      state="normal" if ok else "disabled").pack(side="left", padx=2)
        if A["osztondij"]:
            vege = "lejárt" if self.ev() > OSZTONDIJ_EV else f"a {OSZTONDIJ_EV}. év végéig tart"
            self.cimke(p, f"Roxforti Ösztöndíjprogram: {vege}.", KIS_D, TINTA2).pack(anchor="w", padx=14)
        lista = ", ".join(f"{n} {a} G" for n, a in TANSZEREK)
        self.cimke(p, f"Kötelező tanszerek minden szeptemberben: {lista} = {TANSZER_AR} G "
                      "(ha az erszényben nincs elég, a széfből vonják le).",
                   KIS_D, TINTA2, wraplength=740, justify="left").pack(anchor="w", padx=14, pady=2)

        hely = sum(BOLT_ID[t]["hely"] for t in A["szoba"])
        self.szakasz(p, "Abszol út – kisebb dolgok", f"Bagolypostán bármikor rendelhetsz. "
                                                    f"A tárgyaknak hely kell a szobarészedben: {hely}/{SZOBA_HELY} hely foglalt.")
        racs = tk.Frame(p, bg=PAPIR)
        racs.pack(fill="x", padx=6)
        ev = self.ev()
        for i, t in enumerate(BOLT):
            megvan = t["id"] in A["szoba"]
            k = tk.Frame(racs, bg=ARANY if megvan else PAPIR2, padx=5, pady=3,
                         highlightthickness=1, highlightbackground=TINTA2)
            k.grid(row=i // 3, column=i % 3, sticky="nsew", padx=2, pady=2)
            racs.columnconfigure(i % 3, weight=1)
            self.cimke(k, t["nev"], ("URW Bookman", 10, "bold")).pack(anchor="w")
            info = f"{self.bolt_ar(t)} G · " + ("elfogyasztod" if t.get("fogy") else f"{t['hely']} hely")
            self.cimke(k, info, ("P052", 9, "italic"), TINTA2).pack(anchor="w")
            hsz = hat_szoveg(t["hatas"]) + (f"\nMinden körben: {hat_szoveg(t['kor'])}" if any(t.get("kor", {}).values()) else "")
            self.cimke(k, t["leiras"] + "\n" + hsz, ("P052", 9), wraplength=215, justify="left").pack(anchor="w")
            if megvan:
                self.cimke(k, "✔ A szobádban van", ("P052", 9, "bold")).pack(anchor="w")
                continue
            ok = pz["erszeny"] >= self.bolt_ar(t) and (t.get("fogy") or hely + t["hely"] <= SZOBA_HELY) \
                and ev >= t.get("min_ev", 1)
            miert = "" if ok else (f" [{t['min_ev']}. évtől]" if ev < t.get("min_ev", 1) else
                                   " [nincs elég pénz]" if pz["erszeny"] < self.bolt_ar(t) else " [nincs hely]")
            self.gomb(k, "Megveszem" + miert, lambda t=t: self.vesz(t), bg=TINTA, fg=PAPIR, font=("P052", 9),
                      state="normal" if ok else "disabled").pack(anchor="w")

        self.szakasz(p, "A szobarészed", "Ha nincs hely, kidobhatsz valamit (a pénzt nem kapod vissza).")
        if not A["szoba"]:
            self.cimke(p, "Még üres – csak az ágyad és a ládád van itt.", KIS_D, TINTA2).pack(anchor="w", padx=14)
        for tid in A["szoba"]:
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=12, pady=1)
            if tid in ALLATOK:
                xp = A["allat_xp"].get(tid, 0)
                self.cimke(r, f"♥ {self.allat_nev(tid)} ({BOLT_ID[tid]['nev']}) – {self.allat_szint(tid)}. szint "
                              + ("(max)" if self.allat_szint(tid) >= 10 else f"({xp}/{6 * self.allat_szint(tid) ** 2} XP)"),
                           ("P052", 11, "bold"), VOROS).pack(side="left")
                self.gomb(r, "Játszom vele (1 akció)", lambda tid=tid: self.akcio(lambda: (self.szamol("allat"),
                                                                                          self.allat_jatek(tid))),
                          font=("P052", 9), state="disabled" if A["akcio"] <= 0 else "normal").pack(side="left", padx=4)
                self.gomb(r, "Átnevezés", lambda tid=tid: (self.allat_nevadas(tid), self.ment(), self.fo()),
                          font=("P052", 9)).pack(side="left", padx=2)
            else:
                self.cimke(r, f"✦ {BOLT_ID[tid]['nev']} ({BOLT_ID[tid]['hely']} hely)", KIS).pack(side="left")
                self.gomb(r, "Kidobom", lambda tid=tid: self.kidob(tid), font=("P052", 9)).pack(side="left", padx=6)

    def bank(self, d):
        pz = self.A["penz"]
        if self.ido() == "tan":
            return
        if (d > 0 and pz["szef"] < d) or (d < 0 and pz["erszeny"] < -d):
            return
        pz["szef"] -= d
        pz["erszeny"] += d
        self.log(f"Gringotts: {'kivettél' if d > 0 else 'betettél'} {abs(d)} galleont.")
        self.ment()
        self.fo()

    def bolt_ar(self, t):
        return t["ar"] - 1 if t["ar"] >= 3 and self.A["nyelv"].get("Olasz", 0) >= 50 else t["ar"]

    def vesz(self, t):
        A = self.A
        if A["penz"]["erszeny"] < self.bolt_ar(t):
            return
        A["penz"]["erszeny"] -= self.bolt_ar(t)
        self.hang("penz")
        self.hat(t["hatas"])
        if not t.get("fogy"):
            A["szoba"].append(t["id"])
        if t["id"] in ALLATOK:
            nev = self.allat_nevadas(t["id"])
            self.log(f"♥ Új háziállatod neve: {nev}!")
        for tk_ in t.get("taktika", []):
            if tk_ not in A["taktikak"]:
                A["taktikak"].append(tk_)
                self.log(f"Új kviddics-taktikát tanultál a könyvből: {tk_}!")
        self.log(f"Vásárlás az Abszol úton: {t['nev']} ({t['ar']} G). ({hat_szoveg(t['hatas'])})")
        self.ment()
        self.fo()

    def kidob(self, tid):
        if tid in ALLATOK:
            return
        if not messagebox.askyesno("Kidobás", f"Biztosan kidobod: {BOLT_ID[tid]['nev']}?"):
            return
        self.A["szoba"].remove(tid)
        self.log(f"Kidobtad: {BOLT_ID[tid]['nev']}.")
        self.ment()
        self.fo()

    # Mentés
    def p_mentes(self):
        p = self.panel
        self.hang_var = tk.IntVar(value=1 if self.hang_be else 0)
        hs = tk.Frame(p, bg=PAPIR)
        hs.pack(pady=(10, 0))
        tk.Checkbutton(hs, text="♪ Hangok bekapcsolva", variable=self.hang_var, command=self.hang_kapcsol, font=FEJ2,
                       bg=PAPIR, fg=TINTA, activebackground=PAPIR, selectcolor=PAPIR2).pack(side="left", padx=6)
        self.gomb(hs, "Hangpróba ♪", lambda: [self.root.after(i * 900, lambda n=n: self.hang(n)) for i, n in
                                             enumerate(("fokusz_indit", "fokusz_kesz", "varazslat", "gyozelem"))],
                  font=KIS).pack(side="left")
        self.cimke(p, "A játék minden lépés után automatikusan ment:\nmentesek/mentes.json",
                   SZOV, justify="center").pack(pady=14)
        for t, parancs in [("Mentés fájlba…", self.ment_fajlba), ("Betöltés fájlból…", self.betolt_fajlbol),
                           ("Vissza a kezdőlapra", self.kezdo)]:
            self.gomb(p, t, parancs, font=FEJ, pady=6).pack(fill="x", padx=150, pady=5)

    def ment_fajlba(self):
        os.makedirs(MENTES_MAPPA, exist_ok=True)
        ut = filedialog.asksaveasfilename(initialdir=MENTES_MAPPA, defaultextension=".json",
                                          initialfile=f"{self.A['nev']}_{self.A['kor']}kor.json",
                                          filetypes=[("Mentés", "*.json")])
        if ut:
            with open(ut, "w", encoding="utf-8") as f:
                json.dump(self.A, f, ensure_ascii=False, indent=1)
            messagebox.showinfo("Mentés", "Elmentve!")

    def betolt_fajlbol(self):
        ut = filedialog.askopenfilename(initialdir=MENTES_MAPPA, filetypes=[("Mentés", "*.json")])
        if not ut:
            return
        adat = self.betolt(ut)
        if not adat or "nev" not in adat or not adat.get("haz"):
            messagebox.showerror("Hiba", "Hibás mentésfájl!")
            return
        self.A = javit(adat)
        self.ful = "naplo"
        self.ment()
        self.fo()

    # ================= KVIDDICS FÜL =================
    def p_kviddics(self):
        p = self.gorgeto()
        A = self.A
        kv = A["kviddics"]
        ev, _, k = datum(A["kor"])
        nincs = A["akcio"] <= 0
        self.szakasz(p, f"A(z) {A['haz']} kviddicscsapata",
                     "1. évben csak tartalék lehetsz. 2. évtől próbajátékon beszállhatsz a csapatba. "
                     "A meccseket ÉLŐBEN játszod: menet közben váltasz taktikát, és használod a posztod különleges mozdulatát!")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12, pady=2)
        self.cimke(r, f"Posztod: {kv['szerep'] or 'még nem vagy a csapatban'}", FEJ2).pack(side="left")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12, pady=2)
        self.cimke(r, "Ügyesség:", FEJ2).pack(side="left")
        self.csik(r, kv["ugyes"], szel=260, szin=HAZAK[A["haz"]]).pack(side="left", padx=6)
        self.cimke(r, f"{kv['ugyes']}/100", KIS).pack(side="left")
        kovetkezo = [m for m in MECCS_KOROK if m >= k]
        self.cimke(p, ("Következő bajnoki meccs: " + datum((ev - 1) * 26 + kovetkezo[0] + 1)[1]) if kovetkezo
                   else "Idén már nincs több bajnoki meccs.", KIS_D, TINTA2).pack(anchor="w", padx=14)

        self.szakasz(p, "Jelentkezés a csapatba")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12, pady=2)
        if kv["szerep"] is None:
            self.gomb(r, "Jelentkezem tartaléknak (ingyenes)", self.tartalek, font=("P052", 11),
                      bg=TINTA, fg=PAPIR).pack(side="left", padx=2)
        if kv["szerep"] in (None, "Tartalék"):
            if ev >= 2:
                esely = round(min(0.95, 0.2 + kv["ugyes"] / 120 + A["s"]["egeszseg"] / 500) * 100)
                self.cimke(p, f"Próbajáték (1 akció) – esélyed most kb. {esely}%. Edzéssel nő!", KIS_D, TINTA2).pack(anchor="w", padx=14)
                r2 = tk.Frame(p, bg=PAPIR)
                r2.pack(fill="x", padx=12, pady=2)
                for poz in POSZTOK:
                    self.gomb(r2, f"Próbajáték: {poz}", lambda poz=poz: self.akcio(lambda: self.probajatek(poz)),
                              font=("P052", 11), state="disabled" if nincs else "normal").pack(side="left", padx=2)
            else:
                self.cimke(r, "   Próbajátékra csak 2. évtől mehetsz!", KIS_D, VOROS).pack(side="left")
        else:
            self.cimke(r, f"✔ Tagja vagy a csapatnak ({kv['szerep']})!", ("P052", 11, "bold"), ZOLD2).pack(side="left")

        self.szakasz(p, "Edzés és meccs")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12, pady=2)
        self.gomb(r, "Edzés (1 akció)", lambda: self.akcio(self.edzes), font=("P052", 11),
                  state="disabled" if nincs or kv["szerep"] is None else "normal").pack(side="left", padx=2)
        self.gomb(r, "⚡ Edzőmeccs ÉLŐBEN (1 akció)", lambda: self.akcio_jatek(
            lambda: self.kviddics_meccs(self.fo, eles=False)), font=("P052", 11, "bold"), bg=VOROS, fg="#f3e2b5",
            state="disabled" if nincs or kv["szerep"] is None else "normal").pack(side="left", padx=2)
        self.cimke(p, "Posztok különleges mozdulatai: Hajtó – lövés kapura · Terelő – gurkó az ellenfélre · "
                      "Őrző – vetődés (kevesebb gólt kaptok) · Fogó – cikesz-hajsza (150 pont, vége a meccsnek!)",
                   KIS_D, TINTA2, wraplength=740, justify="left").pack(anchor="w", padx=14, pady=4)
        self.taktika_szakasz(p)

    def akcio_jatek(self, fn):
        """Akció elhasználása egy minijátékhoz (párbaj, meccs)."""
        if self.A["akcio"] <= 0:
            messagebox.showinfo("Nincs több akció", "Ebben a körben elfogytak az akcióid.")
            return
        self.A["akcio"] -= 1
        self.ment()
        fn()

    # ================= ÉLŐ KVIDDICSMECCS =================
    def kviddics_meccs(self, vissza, eles=True, poz=None, ellen=None):
        self.torol()
        A = self.A
        kv = A["kviddics"]
        poz = poz or (kv["szerep"] if kv["szerep"] in POSZTOK else "Hajtó")
        iskolakozi = ellen is not None
        if not ellen and A["haz"] in ELLENSEGES_HAZ and random.random() < 0.4:
            ellen = ELLENSEGES_HAZ[A["haz"]]
            iskolakozi = False
        ellen = ellen or random.choice([h for h in HAZAK if h != A["haz"]])
        rangado = ELLENSEGES_HAZ.get(A["haz"]) == ellen
        ellen_szin = HAZAK.get(ellen) or ISKOLAK.get(ellen, "#444")
        cim = f"{'Iskolaközi meccs' if iskolakozi else 'Bajnoki meccs' if eles else 'Edzőmeccs'}: {A['haz']} – {ellen}"
        if rangado:
            cim = "✦ RANGADÓ! ✦  " + cim
        self.cimke(self.lap, cim, FEJ, VOROS).pack()
        c = tk.Canvas(self.lap, height=310, bg="#7fb4e0", highlightthickness=0)
        c.pack(fill="x", pady=2)
        self.root.update_idletasks()
        W = c.winfo_width() if c.winfo_width() > 300 else 800
        H = 310
        for i in range(20):                                     # ég
            c.create_rectangle(0, i * 4, W, i * 4 + 5, fill=mix("#4f86c6", "#a9d1f0", i / 20), width=0)
        for i in range(0, int(W), 24):                          # lelátók a házak színeiben
            szin = HAZAK[A["haz"]] if i < W / 2 else ellen_szin
            c.create_rectangle(i, 60, i + 22, 78, fill=szin if (i // 24) % 2 else mix(szin, "#ffffff", 0.35), width=0)
        c.create_oval(15, 85, W - 15, H - 8, fill="#4f8a3a", outline="#3b6b2b", width=3)
        c.create_oval(W / 2 - 40, H / 2 + 5, W / 2 + 40, H / 2 + 45, outline="#9fd48a", width=2)
        for x in (60, W - 60):                                  # karikák
            for dx, mag in ((-22, 70), (0, 95), (22, 70)):
                xx = x + dx
                c.create_line(xx, H - 25, xx, H - 25 - mag + 10, fill="#d9c27a", width=3)
                c.create_oval(xx - 9, H - 25 - mag - 8, xx + 9, H - 25 - mag + 10, outline="#f0d890", width=3)
        km = {"us": 0, "them": 0, "n": 0, "t": 0, "cd": 0, "ved": 0, "gurko": 0, "cikesz": False, "vege": False,
              "vissza": vissza, "eles": eles, "ellen": ellen, "poz": poz, "W": W, "H": H, "c": c,
              "labda": [W / 2, H / 2 + 25], "labda_cel": [W / 2, H / 2 + 25], "dots": [],
              "ero": 0.065 + self.ev() * 0.004 + random.uniform(0, 0.025) + (0.0 if eles else -0.02) + (0.02 if iskolakozi else 0),
              "serules": 0, "rangado": rangado}
        for oldal in (0, 1):
            for j in range(7):
                x, y = random.uniform(W * 0.2, W * 0.8), random.uniform(110, H - 40)
                sajat = oldal == 0 and j == 0
                r = 8 if sajat else 6
                szin = HAZAK[A["haz"]] if oldal == 0 else ellen_szin
                i = c.create_oval(x - r, y - r, x + r, y + r, fill=szin,
                                  outline=ARANY if sajat else ("white" if oldal == 0 else "black"), width=3 if sajat else 1)
                km["dots"].append({"i": i, "x": x, "y": y, "cx": x, "cy": y, "o": oldal, "r": r})
        km["labda_i"] = c.create_oval(0, 0, 0, 0, fill="#8b2f1a", outline="#3a140a")
        km["cikesz_i"] = c.create_oval(0, 0, 0, 0, fill="#ffd700", outline="#fff6a0", state="hidden")
        km["cik"] = [W / 2, 120]
        km["tabla"] = c.create_text(W / 2, 22, text="", font=("URW Bookman", 18, "bold"), fill="white")
        km["ido_t"] = c.create_text(W / 2, 46, text="", font=("P052", 11, "bold"), fill="white")
        c.create_text(14, 22, anchor="w", text=f"Te: {poz} (arany karika)", font=("P052", 10, "bold"), fill="white")
        self.km = km
        # vezérlők
        v = tk.Frame(self.lap, bg=PAPIR)
        v.pack(fill="x")
        self.km_kom = self.cimke(v, "Lee Jordan: „Üdv mindenkinek! A Griffendél és a Mardekár – az évszázad rangadója! "
                                    "A két ház UTÁLJA egymást!”" if rangado else "Lee Jordan: „Üdv mindenkinek! Kezdődik a meccs!”", ("P052", 12, "italic"), TINTA,
                                 wraplength=760, justify="left", height=2, anchor="w")
        self.km_kom.pack(fill="x", padx=6)
        s = tk.Frame(v, bg=PAPIR)
        s.pack(fill="x", pady=4)
        self.cimke(s, "Taktika:", FEJ2).pack(side="left", padx=6, anchor="n")
        self.km_tak = tk.StringVar(value="Kiegyensúlyozott")
        tg = tk.Frame(s, bg=PAPIR)
        tg.pack(side="left")
        for i, t in enumerate(self.taktikak_listaja()):
            tk.Radiobutton(tg, text=t, variable=self.km_tak, value=t, indicatoron=False, font=("URW Bookman", 9, "bold"),
                           bg=PAPIR2, fg=TINTA, selectcolor=ARANY, activebackground=ARANY, relief="ridge", bd=2,
                           padx=6, pady=2, cursor="hand2", command=self.km_tak_info).grid(row=i // 3, column=i % 3,
                                                                                          sticky="we", padx=1, pady=1)
        self.km_tak_cimke = self.cimke(v, "", ("P052", 10, "italic"), VOROS)
        self.km_tak_cimke.pack(anchor="w", padx=6)
        self.km_gomb = self.gomb(s, KULONLEGES[poz], self.km_kulonleges, bg=VOROS, fg="#f3e2b5",
                                 font=("URW Bookman", 12, "bold"), padx=10)
        self.km_gomb.pack(side="right", padx=6)
        s2 = tk.Frame(v, bg=PAPIR)
        s2.pack(fill="x", pady=2)
        self.km_tovabb_gomb = self.gomb(s2, "Játsszunk 5 percet  ➜", self.km_kor, bg=TINTA, fg=PAPIR,
                                        font=("URW Bookman", 13, "bold"), padx=16)
        self.km_tovabb_gomb.pack(side="right", padx=6)
        self.cimke(s2, "Körökre osztott meccs: 1) válassz taktikát  2) ha akarod, használd a mozdulatod  "
                       "3) játssz 5 percet!\nTámadó: több gól nektek, de több kapott is · Védekező: kevesebb gól mindkét oldalon",
                   KIS_D, TINTA2, justify="left").pack(side="left", padx=6)
        self.km_frissit()
        self.km_tak_info()
        self.km_tick()

    def km_tak_info(self):
        t = self.km_tak.get()
        self.km_tak_cimke.configure(text=f"{t}: {self.taktika_adat(t)['leiras']}")

    def km_frissit(self):
        km = self.km
        km["c"].itemconfigure(km["tabla"], text=f"{self.A['haz']}  {km['us']}  :  {km['them']}  {km['ellen']}")
        km["c"].itemconfigure(km["ido_t"], text=f"{km['n']}. perc" + ("   ✦ A cikesz a pályán!" if km["cikesz"] else ""))
        if km["cd"] > 0:
            self.km_gomb.configure(text=f"{KULONLEGES[km['poz']]} (még {math.ceil(km['cd'] / 5)} kör)", state="disabled")
        elif km["poz"] == "Fogó" and not km["cikesz"]:
            self.km_gomb.configure(text="Cikesz-hajsza (még nem látszik)", state="disabled")
        else:
            self.km_gomb.configure(text=KULONLEGES[km["poz"]], state="normal")

    def km_tick(self):
        km = self.km
        if km["vege"]:
            return
        c, W, H = km["c"], km["W"], km["H"]
        km["t"] += 1
        if km["t"] % 20 == 1:                                  # új célpontok a labda körül
            lx, ly = km["labda_cel"]
            for d in km["dots"]:
                d["cx"] = max(40, min(W - 40, lx + random.uniform(-160, 160)))
                d["cy"] = max(100, min(H - 30, ly + random.uniform(-70, 70)))
        for d in km["dots"]:
            d["x"] += (d["cx"] - d["x"]) * 0.06 + random.uniform(-1.5, 1.5)
            d["y"] += (d["cy"] - d["y"]) * 0.06 + random.uniform(-1.5, 1.5)
            c.coords(d["i"], d["x"] - d["r"], d["y"] - d["r"], d["x"] + d["r"], d["y"] + d["r"])
        lb = km["labda"]
        lb[0] += (km["labda_cel"][0] - lb[0]) * 0.12
        lb[1] += (km["labda_cel"][1] - lb[1]) * 0.12
        c.coords(km["labda_i"], lb[0] - 5, lb[1] - 5, lb[0] + 5, lb[1] + 5)
        if km["cikesz"]:
            ck = km["cik"]
            ck[0] = max(30, min(W - 30, ck[0] + random.uniform(-14, 14)))
            ck[1] = max(95, min(H - 20, ck[1] + random.uniform(-10, 10)))
            c.coords(km["cikesz_i"], ck[0] - 3, ck[1] - 3, ck[0] + 3, ck[1] + 3)
            c.itemconfigure(km["cikesz_i"], state="normal" if km["t"] % 6 < 4 else "hidden")
        if not km["vege"]:
            self.anim_id = self.root.after(120, self.km_tick)

    def km_kor(self):
        """Egy kör = 5 perc játék a választott taktikával."""
        km = self.km
        if km["vege"]:
            return
        elotte = (km["us"], km["them"])
        for _ in range(5):
            self.km_logika()
            if km["vege"]:
                return
        d_us, d_them = km["us"] - elotte[0], km["them"] - elotte[1]
        utolso = self.km_kom.cget("text")
        self.km_kom.configure(text=f"Az elmúlt 5 percben: {self.A['haz']} +{d_us}, {km['ellen']} +{d_them}.   {utolso}")

    def km_logika(self):
        km = self.km
        A = self.A
        kv = A["kviddics"]["ugyes"]
        W, H = km["W"], km["H"]
        km["n"] += 1
        km["cd"] = max(0, km["cd"] - 1)
        km["ved"] = max(0, km["ved"] - 1)
        km["gurko"] = max(0, km["gurko"] - 1)
        tk_ = self.taktika_adat(self.km_tak.get())
        km["tk"] = tk_
        p_us = 0.055 + kv / 1100 + tk_.get("tam", 0)
        p_them = (km["ero"] + tk_.get("vedp", 0)) * tk_.get("vedx", 1)
        if random.random() < tk_.get("faul", 0) / 5:
            km["them"] += 10
            self.km_kom.configure(text="Lee Jordan: „Szabálytalanság! Büntetődobás az ellenfélnek… és gól.”")
        if random.random() < tk_.get("serules", 0) / 5:
            km["serules"] += 1
            self.km_kom.configure(text="Lee Jordan: „Ez a zuhanás fájt! De a csapat folytatja!”")
        if A.get("idojaras") in ("esos", "havas"):        # csúszós kvaff
            p_us *= 0.85
            p_them *= 0.85
        if km["ved"]:
            p_them *= 0.3
        if km["gurko"]:
            p_them *= 0.5
        r = random.random()
        if r < p_us:
            km["us"] += 10
            self.hang("gol")
            km["labda_cel"] = [W - 60, H - 100]
            self.km_kom.configure(text=random.choice([f"Lee Jordan: „GÓÓÓL! {A['haz']} szerez 10 pontot!”",
                                                      "Lee Jordan: „Gyönyörű lövés, be a középső karikába!”"]))
        elif r < p_us + p_them:
            km["them"] += 10
            km["labda_cel"] = [60, H - 100]
            self.km_kom.configure(text=f"Lee Jordan: „Gól… a(z) {km['ellen']} szerez 10 pontot. Ajjaj.”")
        else:
            km["labda_cel"] = [random.uniform(W * 0.2, W * 0.8), random.uniform(110, H - 40)]
            if random.random() < 0.12:
                self.km_kom.configure(text=random.choice(LEE))
        if not km["cikesz"] and km["n"] >= 10 and random.random() < 0.12:
            km["cikesz"] = True
            self.km_kom.configure(text="Lee Jordan: „Ott a cikesz! A fogók utána vetik magukat!”")
        if km["cikesz"]:
            ellen_fogo = (0.004 + km["n"] * 0.00035) * (0.5 if km["gurko"] else 1) * \
                (0.7 if A.get("idojaras") in ("viharos", "kodos") else 1)
            sajat_fogo = 0 if km["poz"] == "Fogó" else (0.004 + km["n"] * 0.00035 + kv / 30000) * tk_.get("cik_sajat", 1)
            ellen_fogo *= tk_.get("cik_ellen", 1)
            x = random.random()
            if x < sajat_fogo:
                return self.km_vege(True)
            if x < sajat_fogo + ellen_fogo:
                return self.km_vege(False)
        if km["n"] >= 80:
            self.km_kom.configure(text="Lee Jordan: „Lefújták! Senki sem kapta el a cikeszt!”")
            return self.km_vege(None)
        self.km_frissit()

    def km_kulonleges(self):
        km = self.km
        if km["vege"] or km["cd"] > 0:
            return
        self.hang("varazslat")
        kv = self.A["kviddics"]["ugyes"]
        W, H = km["W"], km["H"]
        poz = km["poz"]
        if poz == "Hajtó":
            km["cd"] = 5
            if random.random() < 0.35 + kv / 250:
                km["us"] += 10
                self.hang("gol")
                km["labda_cel"] = [W - 60, H - 100]
                self.km_kom.configure(text="Lee Jordan: „A TE LÖVÉSED! GÓL! Fantasztikus!”")
            else:
                self.km_kom.configure(text="Lee Jordan: „Lövés… és az őrző kivédi! Majdnem!”")
        elif poz == "Őrző":
            km["cd"], km["ved"] = 10, 5
            self.km_kom.configure(text="Lee Jordan: „Hatalmas vetődés! Ezt a karikát most senki sem találja el!”")
        elif poz == "Terelő":
            km["cd"], km["gurko"] = 10, 6
            self.km_kom.configure(text="Lee Jordan: „Gurkó telibe! Az ellenfél fogója is megszédült!”")
        elif poz == "Fogó":
            if not km["cikesz"]:
                return
            km["cd"] = 5
            if random.random() < (0.07 + kv / 300 + km["n"] * 0.002) * km.get("tk", {}).get("cik_sajat", 1):
                return self.km_vege(True)
            self.km_kom.configure(text="Lee Jordan: „Zuhanórepülés… de a cikesz kicsúszott az ujjai közül!”")
        self.km_frissit()

    def km_vege(self, mi_fogtuk):
        km = self.km
        km["vege"] = True
        self.km_tovabb_gomb.configure(state="disabled")
        c, W, H = km["c"], km["W"], km["H"]
        self.root.after(700, lambda: self.hang("gyozelem" if km["us"] > km["them"] else "vereseg"))
        if mi_fogtuk is True:
            self.hang("cikesz")
            km["us"] += 150
            self.km_kom.configure(text="Lee Jordan: „ELKAPTÁK A CIKESZT! +150 pont! Vége a meccsnek!”")
        elif mi_fogtuk is False:
            km["them"] += 150
            self.km_kom.configure(text=f"Lee Jordan: „A(z) {km['ellen']} fogója elkapta a cikeszt… +150 pont nekik.”")
        self.km_frissit()
        nyert = km["us"] > km["them"]
        dontetlen = km["us"] == km["them"]
        self.km_utolso = nyert
        c.create_rectangle(W / 2 - 220, H / 2 - 60, W / 2 + 220, H / 2 + 70, fill=PAPIR, outline=ARANY, width=4)
        c.create_text(W / 2, H / 2 - 30, text="GYŐZELEM!" if nyert else ("DÖNTETLEN" if dontetlen else "VERESÉG"),
                      font=("URW Bookman", 26, "bold"), fill=ZOLD2 if nyert else VOROS)
        c.create_text(W / 2, H / 2 + 5, text=f"{self.A['haz']} {km['us']} : {km['them']} {km['ellen']}",
                      font=("URW Bookman", 14, "bold"), fill=TINTA)
        if km["eles"]:
            h = {"hirnev": 8, "boldog": 6, "kv": 3, "hp": 30} if nyert else {"boldog": -4, "kv": 2} if not dontetlen else {"kv": 2}
            if nyert:
                self.A["szamlalo"]["meccs"] = self.A["szamlalo"].get("meccs", 0) + 1
            if km.get("rangado"):                       # a rangadó a legfontosabb meccs!
                h = {kk: (vv * 2 if vv > 0 else vv - 3) for kk, vv in h.items()}
        else:
            h = {"kv": 4, "boldog": 3} if nyert else {"kv": 2}
        b = self.gomb(self.lap, "Tovább  ➜", lambda: self.km_tovabb(h, nyert, dontetlen), bg=VOROS, fg="#f3e2b5",
                      font=FEJ2, padx=20)
        c.create_window(W / 2, H / 2 + 45, window=b)

    def km_tovabb(self, h, nyert, dontetlen):
        km = self.km
        if km.get("serules"):
            h = dict(h)
            h["egeszseg"] = h.get("egeszseg", 0) - 4 * km["serules"]
        self.hat(h)
        eredm = "GYŐZELEM" if nyert else ("döntetlen" if dontetlen else "vereség")
        self.log(f"Kviddics ({'bajnoki meccs' if km['eles'] else 'edzőmeccs'}) – {self.A['haz']} {km['us']} : "
                 f"{km['them']} {km['ellen']}: {eredm}. ({hat_szoveg(h)})")
        self.ment()
        km["vissza"]()

    # ================= PÁRBAJ (körökre osztva, időzítővel) =================
    def parbaj_indit(self, nev):
        A = self.A
        if nev == "?":
            riv = [n for n, p in A["diak"].items() if p <= -20]
            nev = random.choice(riv) if riv else random.choice([n for n, (h, e) in DIAKOK.items() if e <= self.ev()])
        plusz = {"Párbajbajnok-jelölt": 15, "Gyakorlóbábu": -20}.get(nev, 0)
        if nev == ELLENSEG:
            plusz = self.ev() * 6 + (20 if self.ev() == 7 else 0)

        def vissza(gyoz):
            if nev == "Gyakorlóbábu":
                h = {"varazs": 2} if gyoz else {"varazs": 1}
            elif gyoz and nev == ELLENSEG:
                h = {"hirnev": 10, "varazs": 5, "vp": 3, "hp": 30}
                A["szamlalo"]["corvin"] = A["szamlalo"].get("corvin", 0) + 1
                A["szamlalo"]["parbaj"] = A["szamlalo"].get("parbaj", 0) + 1
            elif gyoz:
                h = {"hirnev": 5, "varazs": 3, "vp": 1, "hp": 5}
                A["szamlalo"]["parbaj"] = A["szamlalo"].get("parbaj", 0) + 1
                if nev in A["diak"]:
                    h["@" + nev] = -3
            elif nev == ELLENSEG:
                h = {"egeszseg": -8, "boldog": -5, "hirnev": -3}
            else:
                h = {"egeszseg": -6, "boldog": -3, "varazs": 1}
            self.hat(h)
            self.log(f"⚔ Párbaj – {nev}: {'GYŐZTÉL!' if gyoz else 'vesztettél.'} ({hat_szoveg(h)})")
            self.ment()
            self.fo()
        self.parbaj(nev, vissza, plusz)

    def parbaj_verseny(self, fordulo, ellenfelek=None):
        A = self.A
        if not ellenfelek:
            jo = [n for n, (h, e) in DIAKOK.items() if e <= self.ev() and n != ELLENSEG]
            ellenfelek = random.sample(jo, 3)
        cim = ["Negyeddöntő", "Elődöntő", "DÖNTŐ"][fordulo - 1]
        nev = ellenfelek[fordulo - 1]
        messagebox.showinfo("Iskolai Párbajverseny", f"{cim}!\nEllenfeled: {nev}")

        def vissza(gyoz):
            if gyoz and fordulo < 3:
                self.hat({"hirnev": 2, "hp": 5})
                self.log(f"⚔ Párbajverseny – {cim}: legyőzted {nev}-t! Továbbjutottál.")
                self.ment()
                return self.parbaj_verseny(fordulo + 1, ellenfelek)
            if gyoz:
                h = {"hirnev": 15, "hp": 50, "vp": 5, "boldog": 8}
                A["szamlalo"]["verseny"] = A["szamlalo"].get("verseny", 0) + 1
                A["szamlalo"]["parbaj"] = A["szamlalo"].get("parbaj", 0) + 3
                self.log(f"✦ MEGNYERTED AZ ISKOLAI PÁRBAJVERSENYT! Tiéd az Ezüst Pálca-kupa! ({hat_szoveg(h)})")
                messagebox.showinfo("Bajnok!", "✦ Megnyerted az Iskolai Párbajversenyt! ✦\nTiéd az Ezüst Pálca-kupa!")
            else:
                h = [{"varazs": 1}, {"varazs": 2, "hirnev": 2}, {"varazs": 3, "hirnev": 5, "hp": 15}][fordulo - 1]
                self.log(f"⚔ Párbajverseny – kiestél a(z) {cim.lower()}ben {nev} ellen. ({hat_szoveg(h)})")
            self.hat(h)
            self.ment()
            self.fo()
        self.parbaj(nev, vissza, (fordulo - 1) * 8)

    def varazslo_rajz(self, c, x, y, szin, irany, tag):
        c.create_polygon(x - 24, y + 62, x + 24, y + 62, x + 6, y - 2, x - 6, y - 2, fill=szin, outline="#111", tags=tag)
        c.create_oval(x - 11, y - 26, x + 11, y - 4, fill="#f0cfa6", outline="#5a3a22", tags=tag)
        c.create_polygon(x - 15, y - 20, x + 15, y - 20, x + irany * 6, y - 58, fill="#2a2040", outline="#111", tags=tag)
        c.create_line(x + irany * 10, y + 18, x + irany * 42, y + 4, fill="#6b4423", width=4, tags=tag)
        return x + irany * 42, y + 4

    def parbaj(self, nev, vissza, plusz=0, boss=None):
        self.torol()
        A = self.A
        ev = self.ev()
        cim = ("✦ FŐELLENSÉG" if boss and not boss.get("csoport") else "⚔ RAJTAÜTÉS" if boss else "⚔  Párbaj")
        self.cimke(self.lap, f"{cim}: {A['nev']}  vs.  {nev}", FEJ, VOROS).pack()
        self.cimke(self.lap, "Átok > trükk · trükk > pajzs · pajzs > átok · kitérés 50% · Minden varázslat MANÁBA kerül "
                             "(körönként +3 visszatölt) · Trükk után átok = KOMBÓ (x1,5) · Figyeld az ellenfél jeleit!",
                   KIS_D, TINTA2, wraplength=800).pack()
        c = tk.Canvas(self.lap, height=310, bg="#1a1428", highlightthickness=0)
        c.pack(fill="x", pady=4)
        self.root.update_idletasks()
        W = c.winfo_width() if c.winfo_width() > 300 else 800
        for i in range(30):
            c.create_rectangle(0, i * 8, W, i * 8 + 9, fill=mix("#120d22", "#3a2c55", i / 30), width=0)
        for x in (W * 0.25, W * 0.5, W * 0.75):                 # zászlók
            c.create_polygon(x - 18, 0, x + 18, 0, x + 18, 60, x, 72, x - 18, 60, fill="#5a1a1a", outline="#c9a040")
        for _ in range(12):                                       # lebegő gyertyák
            gx, gy = random.uniform(20, W - 20), random.uniform(70, 130)
            c.create_rectangle(gx - 2, gy, gx + 2, gy + 12, fill="#efe6cc", width=0)
            c.create_oval(gx - 3, gy - 7, gx + 3, gy, fill="#ffd36b", width=0)
        c.create_rectangle(0, 245, W, 310, fill="#3a2a1a", width=0)
        c.create_rectangle(W / 2 - 220, 236, W / 2 + 220, 250, fill="#5a3a22", width=0)
        ellen_haz = DIAKOK.get(nev, (random.choice(list(HAZAK)), 1))[0]
        hegy1 = self.varazslo_rajz(c, 150, 175, HAZAK[A["haz"]], 1, "en")
        if boss and not boss.get("csoport"):
            hegy2 = self.szorny_rajz(c, W - 150, 175, boss["szin"], "o")
        elif boss:
            for dx in (60, -60):
                self.varazslo_rajz(c, W - 150 + dx, 185, "#2a2a3a", -1, "o")
            hegy2 = self.varazslo_rajz(c, W - 150, 175, boss["szin"], -1, "o")
        else:
            hegy2 = self.varazslo_rajz(c, W - 150, 175, HAZAK.get(ellen_haz, "#444"), -1, "o")
        en_max = 60 + A["s"]["varazs"] // 2 + A["s"]["egeszseg"] // 10
        o_max = boss["hp"] if boss else max(30, 45 + ev * 12 + plusz + random.randint(0, 10))
        mana_max = 8 + A["s"]["varazs"] // 15
        pb = {"c": c, "W": W, "en": en_max, "en_max": en_max, "o": o_max, "o_max": o_max, "kor": 0, "var": False,
              "vissza": vissza, "nev": nev, "hegy1": hegy1, "hegy2": hegy2, "utolso": None, "ev": ev,
              "mana": mana_max, "mana_max": mana_max, "o_mana": 8 + ev, "o_mana_max": 8 + ev,
              "en_all": None, "o_all": None, "kombo": False, "o_terv": None,
              "lepesek": boss["lepesek"] if boss else None, "max_kor": 20 if boss else 15}
        if boss:
            pb["o_mana"] = pb["o_mana_max"] = 30
        c.create_text(30, 14, anchor="w", text=A["nev"], font=FEJ2, fill="#f3e2b5")
        c.create_text(W - 30, 14, anchor="e", text=nev, font=FEJ2, fill="#f3e2b5")
        for x0 in (30, W - 280):
            c.create_rectangle(x0, 26, x0 + 250, 40, outline="#f3e2b5")
            c.create_rectangle(x0, 44, x0 + 250, 52, outline="#7fb0ff")
        pb["en_csik"] = c.create_rectangle(31, 27, 279, 39, fill="#4caf50", width=0)
        pb["o_csik"] = c.create_rectangle(W - 279, 27, W - 31, 39, fill="#4caf50", width=0)
        pb["en_m"] = c.create_rectangle(31, 45, 279, 51, fill="#4a8cff", width=0)
        pb["o_m"] = c.create_rectangle(W - 279, 45, W - 31, 51, fill="#4a8cff", width=0)
        pb["en_t"] = c.create_text(155, 64, text="", font=("P052", 10), fill="#f3e2b5")
        pb["o_t"] = c.create_text(W - 155, 64, text="", font=("P052", 10), fill="#f3e2b5")
        pb["en_allt"] = c.create_text(150, 92, text="", font=("P052", 11, "bold"), fill="#ffb060")
        pb["o_allt"] = c.create_text(W - 150, 92, text="", font=("P052", 11, "bold"), fill="#ffb060")
        pb["szoveg"] = c.create_text(W / 2, 150, text="Hajoljatok meg… és kezdődjék a párbaj!", font=("P052", 12, "bold"),
                                     fill="#f3e2b5", width=W - 400, justify="center")
        pb["jel"] = c.create_text(W / 2, 92, text="", font=("P052", 11, "italic"), fill="#9fd4ff", width=W - 400,
                                  justify="center")
        pb["kor_t"] = c.create_text(W / 2, 275, text="", font=("URW Bookman", 12, "bold"), fill="#f3e2b5")
        self.pb = pb
        lista = [("Szikraszórás", "tamad", 8)] + \
                [(VARAZS_NEV[i], *PARBAJ_TIP[i]) for i in A["varazs"] if i in PARBAJ_TIP] + [("Kitérés", "kiter", 0)]
        pb["protmax"] = "protmax" in A["varazs"]
        g = tk.Frame(self.lap, bg=PAPIR)
        g.pack(fill="x")
        pb["gombok"] = []
        for i, sp in enumerate(lista):
            kts = self.pb_koltseg(sp)
            extra = f" · {PB_ALLAPOT[sp[0]][0]} {int(PB_ALLAPOT[sp[0]][1] * 100)}%" if sp[0] in PB_ALLAPOT else ""
            sz = f"{sp[0]}\n{TIP_NEV[sp[1]]}{' ' + str(sp[2]) if sp[2] else ''} · {kts} mana{extra}"
            b = tk.Button(g, text=sz, command=lambda sp=sp: self.pb_valaszt(sp), font=("P052", 9, "bold"),
                          bg=mix(TIP_SZIN[sp[1]], PAPIR, 0.55), fg=TINTA, activebackground=ARANY, relief="ridge",
                          bd=2, cursor="hand2", disabledforeground="#8a7a5a", wraplength=170)
            b.grid(row=i // 4, column=i % 4, sticky="we", padx=2, pady=2)
            g.columnconfigure(i % 4, weight=1)
            pb["gombok"].append((b, sp))
        if len(lista) <= 2:
            self.cimke(self.lap, "Tipp: tanulj párbaj-varázslatokat (Lefegyverzés, Pajzsbűbáj…) a Varázslatok fülön!",
                       KIS_D, VOROS).pack()
        self.pb_frissit()
        self.anim_id = self.root.after(700, self.pb_kor_indit)

    def pb_koltseg(self, sp):
        nev, tip, ero = sp
        if nev == "Szikraszórás" or tip == "kiter":
            return 0
        return {"tamad": max(2, ero // 7), "trukk": 2 + ero // 10, "pajzs": 2, "gyogy": 4}.get(tip, 1)

    def pb_frissit(self):
        pb = self.pb
        c, W = pb["c"], pb["W"]
        for kulcs, x0, x1, t in (("en", 31, 279, "en_t"), ("o", W - 279, W - 31, "o_t")):
            arany = max(0, pb[kulcs]) / pb[kulcs + "_max"]
            c.coords(pb[kulcs + "_csik"], x0, 27, x0 + (x1 - x0) * arany, 39)
            c.itemconfigure(pb[kulcs + "_csik"], fill="#4caf50" if arany > 0.5 else "#e0b030" if arany > 0.25 else "#d04030")
            mk = "mana" if kulcs == "en" else "o_mana"
            c.coords(pb[kulcs + "_m"], x0, 45, x0 + (x1 - x0) * pb[mk] / pb[mk + "_max"], 51)
            c.itemconfigure(pb[t], text=f"Életerő {max(0, pb[kulcs])}/{pb[kulcs + '_max']}   Mana {pb[mk]}/{pb[mk + '_max']}")
        c.itemconfigure(pb["en_allt"], text=f"⚠ {pb['en_all']}" if pb["en_all"] else ("KOMBÓ KÉSZ!" if pb["kombo"] else ""))
        c.itemconfigure(pb["o_allt"], text=f"⚠ {pb['o_all']}" if pb["o_all"] else "")

    def pb_jelzes(self, terv):
        """Mit árul el az ellenfél testtartása? (75%-ban igaz, okos diáknak 90%)"""
        jelek = {"tamad": "pálcája vörösen izzik – erős ÁTKOT készít!",
                 "trukk": "cselesen forgatja a pálcáját – TRÜKKÖT tervez!",
                 "pajzs": "védekező állásba húzódik – PAJZZSAL készül…",
                 "kiter": "lábujjhegyre áll, mintha félre akarna UGRANI…",
                 "gyogy": "a sebeit tapogatja – GYÓGYÍTANA…",
                 "semmi": "meg sem tud mozdulni!"}
        pontos = 0.9 if self.A["s"]["okos"] >= 60 else 0.75
        tip = terv[1]
        if tip != "semmi" and random.random() > pontos:
            tip = random.choice([t for t in ("tamad", "trukk", "pajzs", "kiter") if t != tip])
        return f"{self.pb['nev']} {jelek[tip]}"

    def pb_kor_indit(self):
        pb = self.pb
        if not pb["c"].winfo_exists():
            return
        pb["kor"] += 1
        pb["mana"] = min(pb["mana_max"], pb["mana"] + (3 if pb["kor"] > 1 else 0))
        pb["o_mana"] = min(pb["o_mana_max"], pb["o_mana"] + (3 if pb["kor"] > 1 else 0))
        pb["o_terv"] = ("(nem tud varázsolni)", "semmi", 0) if pb["o_all"] else self.pb_ellenfel()
        pb["c"].itemconfigure(pb["jel"], text="Jel: " + self.pb_jelzes(pb["o_terv"]))
        self.pb_frissit()
        if pb["en_all"]:
            pb["c"].itemconfigure(pb["kor_t"], text=f"{pb['kor']}. kör – {pb['en_all']} vagy, most nem tudsz varázsolni!")
            pb["var"] = True
            self.anim_id = self.root.after(1500, lambda: self.pb_valaszt(None))
            return
        pb["var"] = True
        pb["c"].itemconfigure(pb["kor_t"], text=f"{pb['kor']}. kör – válassz varázslatot!")
        for b, sp in pb["gombok"]:
            b.configure(state="normal" if self.pb_koltseg(sp) <= pb["mana"] else "disabled")

    def pb_ellenfel(self):
        pb = self.pb
        lista = [x for x in (pb.get("lepesek") or ELLEN_VARAZS) if x[3] <= pb["ev"] and self.pb_koltseg(x[:3]) <= pb["o_mana"]]
        if not lista:
            lista = [("Pihen", "kiter", 0, 0)]
        sulyok = []
        for nev, tip, ero, _ in lista:
            s = 1.0 + ero / 20
            if pb["utolso"] == "tamad" and tip == "pajzs":
                s += 1.5
            if pb["utolso"] == "pajzs" and tip == "trukk":
                s += 1.5
            if pb["utolso"] == "trukk" and tip == "tamad":
                s += 1.2
            if pb["o"] < pb["o_max"] * 0.3 and tip == "kiter":
                s += 1
            sulyok.append(s)
        nev, tip, ero, _ = random.choices(lista, sulyok)[0]
        return nev, tip, ero

    def pb_hatas(self, att, ved, szorzo, ved_protmax):
        """Visszaad: (sebzés, visszavert sebzés, szöveg, talált-e)."""
        nev, tip, ero = att
        if tip not in ("tamad", "trukk"):
            return 0, 0, "", False
        vtip = ved[1]
        if vtip == "kiter" and random.random() < 0.5:
            return 0, 0, f"{nev} – de félreugrott!", False
        if tip == "tamad" and vtip == "pajzs":
            return 0, (ero // 2 if ved_protmax else ero // 5), f"{nev} – a pajzs visszaverte!", False
        if tip == "trukk" and vtip == "tamad":
            return 0, 0, f"{nev} – de az átok megszakította!", False
        dmg = ero * szorzo * random.uniform(0.85, 1.15)
        sz = f"{nev} – TALÁLT!"
        if random.random() < 0.1:
            dmg *= 2
            sz = f"{nev} – KRITIKUS TALÁLAT!"
        return max(1, round(dmg)), 0, sz, True

    def pb_valaszt(self, sp):
        pb = self.pb
        if not pb["var"] or not pb["c"].winfo_exists():
            return
        pb["var"] = False
        for b, _ in pb["gombok"]:
            b.configure(state="disabled")
        A = self.A
        en = sp or ("(nem tudsz varázsolni)", "semmi", 0)
        o = pb["o_terv"]
        pb["mana"] -= self.pb_koltseg(en) if sp else 0
        if o[1] != "semmi":
            pb["o_mana"] -= self.pb_koltseg(o)
        pb["en_all"] = pb["o_all"] = None
        szorzo = 0.8 + A["s"]["varazs"] / 200
        if A["haz"] == "Griffendél" and pb["kor"] == 1:
            szorzo *= 1.5
        kombo = pb["kombo"] and en[1] == "tamad"
        if kombo:
            szorzo *= 1.5
        d_o, refl_en, t1, talalt1 = self.pb_hatas(en, o, szorzo, False)
        d_en, refl_o, t2, talalt2 = self.pb_hatas(o, en, 1.0, pb["protmax"])
        if en[1] == "gyogy":
            pb["en"] = min(pb["en_max"], pb["en"] + en[2])
            t1 = f"{en[0]} – gyógyultál {en[2]} pontot!"
        if o[1] == "gyogy":
            pb["o"] = min(pb["o_max"], pb["o"] + o[2])
        if talalt1 and en[0] in PB_ALLAPOT and random.random() < PB_ALLAPOT[en[0]][1]:
            pb["o_all"] = PB_ALLAPOT[en[0]][0]
            t1 += f" {pb['nev']} {pb['o_all']}!"
        if talalt2 and o[0] in PB_ALLAPOT and random.random() < PB_ALLAPOT[o[0]][1]:
            pb["en_all"] = PB_ALLAPOT[o[0]][0]
            t2 += f" Te {pb['en_all']} lettél!"
        pb["kombo"] = talalt1 and en[1] == "trukk"
        pb["o"] -= d_o + refl_o
        pb["en"] -= d_en + refl_en
        pb["utolso"] = en[1]
        if not t1:
            t1 = en[0] + (" – védekezel." if en[1] in ("pajzs", "kiter") else "")
        if not t2:
            t2 = o[0] + (" – védekezik." if o[1] in ("pajzs", "kiter") else "")
        if kombo and talalt1:
            t1 = "KOMBÓ! " + t1
        sz = f"Te: {t1}" + (f" (-{d_o})" if d_o else "") + (f" (visszavert: -{refl_o})" if refl_o else "") + \
             f"\n{pb['nev']}: {t2}" + (f" (-{d_en})" if d_en else "") + (f" (visszavert: -{refl_en})" if refl_en else "")
        pb["c"].itemconfigure(pb["szoveg"], text=sz)
        pb["c"].itemconfigure(pb["jel"], text="")
        self.hang("talalat" if d_o > 0 or d_en > 0 else "pajzs" if "pajzs" in (en[1], o[1]) else "varazslat")
        self.pb_effekt(en, pb["hegy1"], pb["hegy2"], "o", d_o > 0)
        self.pb_effekt(o, pb["hegy2"], pb["hegy1"], "en", d_en > 0)
        self.pb_frissit()
        self.anim_id = self.root.after(1500, self.pb_kovetkezo)

    def pb_effekt(self, sp, honnan, hova, cel_tag, talalt):
        c = self.pb["c"]
        tip = sp[1]
        if tip in ("tamad", "trukk"):
            for w, a in ((10, 0.6), (4, 0)):
                c.create_line(*honnan, hova[0], hova[1] + 30, fill=mix(TIP_SZIN[tip], "#ffffff", a), width=w,
                              tags="fx", capstyle="round")
            if talalt:
                for r in (20, 34):
                    c.create_oval(hova[0] - r, hova[1] + 30 - r, hova[0] + r, hova[1] + 30 + r, outline=TIP_SZIN[tip],
                                  width=3, tags="fx")
                c.move(cel_tag, 8 if cel_tag == "o" else -8, 0)
                self.root.after(250, lambda: c.winfo_exists() and c.move(cel_tag, -8 if cel_tag == "o" else 8, 0))
        elif tip == "pajzs":
            x, y = honnan
            c.create_arc(x - 40, y - 60, x + 40, y + 70, start=-70 if x < hova[0] else 110, extent=140,
                         style="arc", outline=TIP_SZIN["pajzs"], width=7, tags="fx")
        elif tip == "gyogy":
            x, y = honnan
            c.create_oval(x - 70, y - 70, x + 10, y + 80, outline=TIP_SZIN["gyogy"], width=4, tags="fx")
        elif tip == "kiter":
            c.move("en" if cel_tag == "o" else "o", 0, -25)
            self.root.after(400, lambda: c.winfo_exists() and c.move("en" if cel_tag == "o" else "o", 0, 25))
        self.root.after(800, lambda: c.winfo_exists() and c.delete("fx"))

    def pb_kovetkezo(self):
        pb = self.pb
        if not pb["c"].winfo_exists():
            return
        if pb["o"] <= 0 or pb["en"] <= 0 or pb["kor"] >= pb.get("max_kor", 15):
            gyoz = pb["o"] / pb["o_max"] < pb["en"] / pb["en_max"]
            return self.pb_vege(gyoz)
        self.pb_kor_indit()

    def pb_vege(self, gyoz):
        self.hang("gyozelem" if gyoz else "vereseg")
        pb = self.pb
        c, W = pb["c"], pb["W"]
        c.create_rectangle(W / 2 - 200, 110, W / 2 + 200, 230, fill=PAPIR, outline=ARANY, width=4)
        c.create_text(W / 2, 140, text="GYŐZTÉL!" if gyoz else "VESZTETTÉL…", font=("URW Bookman", 24, "bold"),
                      fill=ZOLD2 if gyoz else VOROS)
        c.create_text(W / 2, 172, text=f"{pb['nev']} {('legyőzve!' if pb.get('lepesek') else 'pálcája kirepült a kezéből!') if gyoz else 'erősebb volt most.'}",
                      font=KIS, fill=TINTA)
        b = self.gomb(self.lap, "Tovább  ➜", lambda: pb["vissza"](gyoz), bg=VOROS, fg="#f3e2b5", font=FEJ2, padx=20)
        c.create_window(W / 2, 205, window=b)

    # ================= BIZONYÍTVÁNY =================
    def targy_cel(self, t):
        A = self.A
        s = A["s"]
        ev = self.ev()
        cel = {"Átváltoztatástan": (s["okos"] + s["varazs"]) / 2, "Bűbájtan": s["varazs"] * 0.7 + s["okos"] * 0.3,
               "Bájitaltan": s["okos"], "Sötét varázslatok kivédése": s["varazs"] * 0.6 + s["egeszseg"] * 0.4,
               "Gyógynövénytan": s["okos"] * 0.6 + s["egeszseg"] * 0.4, "Csillagászat": s["okos"],
               "Mágiatörténet": s["okos"] * 0.9, "Repülés": A["kviddics"]["ugyes"] * 0.7 + s["egeszseg"] * 0.3,
               "Legendás lények gondozása": (s["okos"] + s["boldog"]) / 2, "Jóslástan": (s["okos"] + s["boldog"]) / 2,
               "Mugliismeret": (s["okos"] + s["boldog"]) / 2}.get(t, s["okos"])
        tanar = {"Átváltoztatástan": "Minerva McGalagony", "Bűbájtan": "Filius Flitwick",
                 "Bájitaltan": "Perselus Piton" if ev <= 5 else "Horatius Lumpsluck",
                 "Sötét varázslatok kivédése": SVK_TANAR.get(ev), "Gyógynövénytan": "Pomona Bimba",
                 "Repülés": "Madam Hooch"}.get(t)
        if tanar:
            cel += (A["tanar"].get(tanar, 10) - 30) / 5
        cel += min(12, 2 * sum(1 for v in VARAZSLATOK if v["kat"] == "Óra" and v["id"] in A["varazs"]))
        ny = A["nyelv"]
        if (t == "Bájitaltan" and ny.get("Német", 0) >= 50) or (t == "Bűbájtan" and ny.get("Latin", 0) >= 50) or \
                (t in ("Csillagászat", "Gyógynövénytan") and ny.get("Kínai", 0) >= 50) or \
                (t == "Legendás lények gondozása" and ny.get("Magyar", 0) >= 50):
            cel += 6
        if A["haz"] == "Hollóhát":
            cel += 5
        return cel - (ev - 1) * 4          # minden évben nehezebb az anyag

    def jegyek_valtozas(self):
        A = self.A
        for t in aktiv_targyak(self.ev(), self.A):
            p = A["jegy"].setdefault(t, 50)
            A["jegy"][t] = max(0, min(100, round(p + (self.targy_cel(t) - p) * 0.12 + random.uniform(-3, 3))))
        self.elismeres_ellenoriz()

    def tanul_targy(self, t):
        self.szamol("tanul")
        d = 6 + (2 if self.A["haz"] == "Hollóhát" else 0)
        elotte = jegy(self.A["jegy"].get(t, 50))[0]
        self.hat({"j:" + t: d, "okos": 1})
        utana = jegy(self.A["jegy"][t])[0]
        self.elismeres_ellenoriz()
        self.log(f"Tanultál: {t} (+{d} pont)." + (f" Javítottál: {elotte} → {utana}!" if utana != elotte else ""))

    def atlag(self, jegyek, targyak):
        ertek = [JEGY_ERTEK[jegy(jegyek.get(t, 50))[0]] for t in targyak]
        return sum(ertek) / len(ertek)

    def p_bizi(self):
        p = self.gorgeto()
        A = self.A
        ev = self.ev()
        nincs = A["akcio"] <= 0
        borito = tk.Frame(p, bg="#5a2d16", padx=10, pady=10)
        borito.pack(fill="x", padx=10, pady=8)
        lapok = tk.Frame(borito, bg="#3a1d0e")
        lapok.pack(fill="x")
        bal = tk.Frame(lapok, bg="#f3e6c4", padx=14, pady=10)
        bal.pack(side="left", fill="both", expand=True)
        tk.Frame(lapok, bg="#3a1d0e", width=4).pack(side="left", fill="y")
        jobb = tk.Frame(lapok, bg="#f3e6c4", padx=14, pady=10)
        jobb.pack(side="left", fill="both")
        self.cimke(bal, f"Bizonyítvány – {ev}. évfolyam", ("Z003", 24)).pack(anchor="w")
        self.cimke(bal, f"{A['nev']} · {A['haz']}", KIS_D, TINTA2).pack(anchor="w", pady=(0, 6))
        targyak = aktiv_targyak(ev, A)
        for t in targyak:
            pont = A["jegy"].setdefault(t, 50)
            b, n = jegy(pont)
            r = tk.Frame(bal, bg="#f3e6c4")
            r.pack(fill="x", pady=1)
            self.cimke(r, t, ("URW Bookman", 10, "bold"), width=24, anchor="w").pack(side="left")
            self.cimke(r, b, ("URW Bookman", 17, "bold"), JEGY_SZIN[b], width=2).pack(side="left")
            self.cimke(r, n, ("P052", 9, "italic"), TINTA2, width=16, anchor="w").pack(side="left")
            self.csik(r, pont, szel=90, szin=JEGY_SZIN[b]).pack(side="left", padx=4)
            self.gomb(r, "Tanulok", lambda t=t: self.akcio(lambda: self.tanul_targy(t)), font=("P052", 9),
                      state="disabled" if nincs else "normal").pack(side="left", padx=2)
        a = self.atlag(A["jegy"], targyak)
        self.cimke(bal, f"Jelenlegi átlag: {a:.2f}  ({atlag_betu(a)})", ("URW Bookman", 13, "bold"), VOROS).pack(anchor="w", pady=(8, 0))
        self.cimke(jobb, "A jegyek jelentése", FEJ2).pack(anchor="w")
        for hatar, b, n in JEGYEK:
            self.cimke(jobb, f"{b} – {n} ({hatar}+)", ("P052", 10), JEGY_SZIN[b]).pack(anchor="w")
        self.cimke(jobb, "\nMitől javul?", FEJ2).pack(anchor="w")
        self.cimke(jobb, "✦ Okosság, Varázserő…\n✦ jó viszony a tanárral\n✦ Óra-varázslatok\n✦ „Tanulok” gomb (1 akció)\n"
                         "✦ néhány esemény", ("P052", 10), justify="left").pack(anchor="w")
        if A["bizonyitvanyok"]:
            self.cimke(jobb, "\nKorábbi évek", FEJ2).pack(anchor="w")
            for bz in A["bizonyitvanyok"]:
                self.cimke(jobb, f"{bz['ev']}. év: {bz['atlag']:.2f} ({atlag_betu(bz['atlag'])})", ("P052", 10)).pack(anchor="w")
        self.cimke(p, "Év végén, a nyári szünet előtt megkapod a nagy év végi bizonyítványt!", KIS_D, TINTA2).pack()
        hp = A["hazpont"]
        self.szakasz(p, "Házkupa – idei állás", "Házpontot kapsz: jó válaszokért, győzelmekért, K jegyekért, rejtélyekért, "
                                                "vizsgákért… és elveszíthetsz, ha lebuksz!")
        for h in sorted(hp, key=lambda x: -hp[x]):
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=14, pady=1)
            self.cimke(r, h + (" (a te házad)" if h == A["haz"] else ""), ("URW Bookman", 11, "bold"), HAZAK[h],
                       width=24, anchor="w").pack(side="left")
            self.csik(r, max(0, hp[h]), maxi=max(1, max(hp.values())), szel=300, szin=HAZAK[h]).pack(side="left", padx=4)
            self.cimke(r, f"{hp[h]} pont", KIS).pack(side="left")
        self.szakasz(p, f"Érmek ({len(A['eremek'])}/{len(EREMEK)})")
        racs = tk.Frame(p, bg=PAPIR)
        racs.pack(fill="x", padx=10)
        for i, (eid, nev, leiras, _) in enumerate(EREMEK):
            van = eid in A["eremek"]
            k = tk.Frame(racs, bg=ARANY if van else "#d8c79c", padx=4, pady=2, highlightthickness=1,
                         highlightbackground=TINTA2)
            k.grid(row=i // 4, column=i % 4, sticky="nsew", padx=2, pady=2)
            racs.columnconfigure(i % 4, weight=1, uniform="e")
            self.cimke(k, ("✦ " if van else "") + nev, ("URW Bookman", 9, "bold"), "white" if van else "#8a7a5a").pack(anchor="w")
            self.cimke(k, leiras, ("P052", 8), TINTA if van else "#8a7a5a", wraplength=170, justify="left").pack(anchor="w")
        if A["elismeres"]:
            self.szakasz(p, "Tanári elismerések")
            for e in A["elismeres"][-12:]:
                ev_, t = e.split(":", 1)
                self.cimke(p, f"  ★ {ev_}. év – Kiváló jegy: {t}", KIS).pack(anchor="w", padx=10)

    def evvegi_konyv(self, vissza):
        self.torol()
        A = self.A
        ev = self.ev()
        c = tk.Canvas(self.lap, bg="#120e24", highlightthickness=0)
        c.pack(fill="both", expand=True)
        self.root.update_idletasks()
        W = max(700, c.winfo_width())
        H = max(520, c.winfo_height())
        targyak = aktiv_targyak(ev, A)
        eleje = A["jegy_eleje"]
        a_eleje = self.atlag(eleje, targyak)
        a_vege = self.atlag(A["jegy"], targyak)
        A["bizonyitvanyok"].append({"ev": ev, "atlag": round(a_vege, 2)})
        if a_vege >= 5.5:
            jut = {"hirnev": 10, "vp": 5, "g": 5}
            dicseret = "Kiemelkedő! A Roxfort büszke rád. (Gringotts-jutalom is jár!)"
        elif a_vege >= 4.5:
            jut = {"hirnev": 5, "vp": 3}
            dicseret = "Nagyon szép eredmény, csak így tovább!"
        elif a_vege >= 3.5:
            jut = {"vp": 1}
            dicseret = "Rendben van, de jövőre többet is tudnál."
        else:
            jut = {"boldog": -5}
            dicseret = "Ez bizony gyenge lett… a nyáron érdemes tanulni."
        self.hat(jut)
        _, kupa_sz = self.hazkupa_vege()
        self.log(f"Év végi bizonyítvány ({ev}. év): átlag {a_vege:.2f} ({atlag_betu(a_vege)}). {dicseret} ({hat_szoveg(jut)})")
        self.ment()
        bw, bh = min(W - 40, 820), min(H - 30, 500)
        x0 = (W - bw) / 2

        def rajz(y0):
            c.delete("konyv")
            c.create_rectangle(x0 - 10, y0 - 10, x0 + bw + 10, y0 + bh + 10, fill="#5a2d16", outline="#2a1408",
                               width=3, tags="konyv")
            c.create_rectangle(x0, y0, x0 + bw / 2 - 3, y0 + bh, fill="#f3e6c4", outline="#c9b07a", tags="konyv")
            c.create_rectangle(x0 + bw / 2 + 3, y0, x0 + bw, y0 + bh, fill="#f3e6c4", outline="#c9b07a", tags="konyv")
            c.create_line(x0 + bw / 2, y0, x0 + bw / 2, y0 + bh, fill="#3a1d0e", width=6, tags="konyv")
            return y0

        cel_y = (H - bh) / 2
        lepes = [H]

        def becsuszik():
            lepes[0] -= (lepes[0] - cel_y) * 0.18 + 2
            if lepes[0] <= cel_y + 1:
                rajz(cel_y)
                return tartalom(cel_y)
            rajz(lepes[0])
            self.anim_id = self.root.after(25, becsuszik)

        def tartalom(y0):
            lx = x0 + 22
            c.create_text(x0 + bw / 4, y0 + 30, text="Év végi bizonyítvány", font=("Z003", 26), fill=TINTA, tags="konyv")
            c.create_text(x0 + bw / 4, y0 + 58, text=f"{A['nev']} · {A['haz']} · {ev}. évfolyam ({1990 + ev}/{1991 + ev})",
                          font=("P052", 10, "italic"), fill=TINTA2, tags="konyv")
            c.create_text(lx + 200, y0 + 84, text="Év eleje", font=("P052", 9, "bold"), fill=TINTA2, tags="konyv")
            c.create_text(lx + 300, y0 + 84, text="Év vége", font=("P052", 9, "bold"), fill=TINTA2, tags="konyv")
            for i, t in enumerate(targyak):
                y = y0 + 108 + i * 38
                b1 = jegy(eleje.get(t, 50))[0]
                b2 = jegy(A["jegy"].get(t, 50))[0]
                c.create_text(lx, y, anchor="w", text=t, font=("URW Bookman", 10, "bold"), fill=TINTA, width=165, tags="konyv")
                c.create_text(lx + 200, y, text=b1, font=("URW Bookman", 18, "bold"), fill=JEGY_SZIN[b1], tags="konyv")
                if JEGY_ERTEK[b2] > JEGY_ERTEK[b1]:
                    c.create_text(lx + 250, y, text="▲", font=("P052", 18, "bold"), fill="#2f8f2a", tags="konyv")
                elif JEGY_ERTEK[b2] < JEGY_ERTEK[b1]:
                    c.create_text(lx + 250, y, text="▼", font=("P052", 18, "bold"), fill="#c0281e", tags="konyv")
                else:
                    c.create_text(lx + 250, y, text="=", font=("P052", 16, "bold"), fill=TINTA2, tags="konyv")
                c.create_text(lx + 300, y, text=b2, font=("URW Bookman", 18, "bold"), fill=JEGY_SZIN[b2], tags="konyv")
            rx = x0 + bw * 3 / 4
            c.create_text(rx, y0 + 40, text="Összátlag", font=("Z003", 26), fill=TINTA, tags="konyv")
            c.create_text(rx, y0 + 90, text=f"{a_eleje:.2f}  →  {a_vege:.2f}", font=("URW Bookman", 20, "bold"),
                          fill="#2f8f2a" if a_vege > a_eleje else "#c0281e" if a_vege < a_eleje else TINTA, tags="konyv")
            c.create_text(rx, y0 + 140, text=atlag_betu(a_vege), font=("URW Bookman", 54, "bold"),
                          fill=JEGY_SZIN[atlag_betu(a_vege)], tags="konyv")
            c.create_text(rx, y0 + 190, text=dict((b, n) for _, b, n in JEGYEK)[atlag_betu(a_vege)],
                          font=("P052", 13, "italic"), fill=TINTA2, tags="konyv")
            c.create_text(rx, y0 + 240, text=dicseret, font=("P052", 12), fill=TINTA, width=bw / 2 - 50,
                          justify="center", tags="konyv")
            c.create_text(rx, y0 + 285, text=f"Jutalom: {hat_szoveg(jut)}", font=("P052", 11, "bold"), fill=VOROS, tags="konyv")
            c.create_text(rx, y0 + 318, text=kupa_sz, font=("P052", 10, "bold"), fill=HAZAK[self.A["haz"]],
                          width=bw / 2 - 50, justify="center", tags="konyv")
            alairo = "Albus Dumbledore" if ev <= 6 else "Perselus Piton"
            c.create_text(rx, y0 + 365, text=alairo, font=("Z003", 22), fill="#2a2a6a", tags="konyv")
            c.create_line(rx - 100, y0 + 383, rx + 100, y0 + 383, fill=TINTA2, tags="konyv")
            c.create_text(rx, y0 + 397, text="igazgató", font=("P052", 9, "italic"), fill=TINTA2, tags="konyv")
            b = self.gomb(self.lap, "Tovább a nyárba  ☀", vissza, bg=VOROS, fg="#f3e2b5", font=FEJ2, padx=20)
            c.create_window(rx, y0 + bh - 40, window=b, tags="konyv")
        rajz(H)
        becsuszik()

    # ================= RAJZOLT FEJLÉC (kastély, évszak, időjárás) =================
    def fejlec_rajz(self):
        A = self.A
        ev, dszov, k = datum(A["kor"])
        ido = idoszak(k)
        honap = (datetime.date(1990 + ev, 9, 1) + datetime.timedelta(days=14 * k)).month
        jaras = A.get("idojaras", "napos")
        c = tk.Canvas(self.lap, height=96, highlightthickness=0, bg=EJ)
        c.pack(fill="x")
        self.root.update_idletasks()
        W = c.winfo_width() if c.winfo_width() > 300 else 840
        if jaras == "viharos":
            eg1, eg2 = "#1c2030", "#3d4660"
        elif jaras in ("esos", "kodos"):
            eg1, eg2 = "#4a5468", "#8a93a6"
        elif jaras == "havas":
            eg1, eg2 = "#7d8aa3", "#d5dce8"
        elif ido == "nyar":
            eg1, eg2 = "#e9905a", "#ffd9a0"
        else:
            eg1, eg2 = "#27407a", "#7aa5d8"
        for i in range(24):
            c.create_rectangle(0, i * 4, W, i * 4 + 5, fill=mix(eg1, eg2, i / 24), width=0)
        if jaras in ("napos",) and ido != "tan":
            c.create_oval(W - 250, 12, W - 220, 42, fill="#fff2a8", outline="")
        elif jaras == "napos":
            c.create_oval(W - 250, 12, W - 222, 40, fill="#f3f0d0", outline="")
        # hegyek, tó
        c.create_polygon(0, 96, 0, 62, W * 0.15, 40, W * 0.3, 66, W * 0.5, 44, W * 0.7, 70, W * 0.85, 46, W, 64, W, 96,
                         fill=mix("#2c3e2a", eg1, 0.3), outline="")
        c.create_rectangle(0, 80, W, 96, fill=mix("#2a4a6a", eg2, 0.35), width=0)
        # kastély-sziluett
        kx = W * 0.62
        sz = "#1d1830"
        for dx, sz_, mag in ((-70, 16, 38), (-45, 22, 58), (-15, 30, 46), (20, 18, 68), (45, 26, 50), (75, 14, 34)):
            c.create_rectangle(kx + dx, 80 - mag, kx + dx + sz_, 82, fill=sz, width=0)
            c.create_polygon(kx + dx - 3, 80 - mag, kx + dx + sz_ + 3, 80 - mag, kx + dx + sz_ / 2, 80 - mag - 16, fill=sz)
        for i in range(10):
            ax, ay = kx - 60 + random.uniform(0, 140), 80 - random.uniform(8, 40)
            c.create_rectangle(ax, ay, ax + 3, ay + 4, fill="#ffd36b", width=0)
        if jaras == "havas" or (honap in (12, 1, 2) and jaras != "esos"):
            c.create_polygon(kx - 74, 80 - 38, kx - 54, 80 - 38, kx - 64, 80 - 50, fill="white")
        # házzászló
        c.create_line(W - 30, 10, W - 30, 70, fill="#ddd", width=2)
        c.create_polygon(W - 30, 12, W - 75, 18, W - 30, 34, fill=HAZAK[A["haz"]], outline=HAZ_INFO[A["haz"]]["masodik"])
        # szöveg
        c.create_text(16, 22, anchor="w", text=A["nev"], font=("URW Bookman", 20, "bold"), fill="white")
        rang = f" · {A['rang']}" if A.get("rang") else ""
        c.create_text(16, 48, anchor="w", text=f"{A['haz']}{rang} · {A['nem']} · {A['ver']} · {A['nemz']}",
                      font=("P052", 11, "bold"), fill="#f3e2b5")
        ido_sz = IDO_NEV[ido] or "Tanítási időszak"
        c.create_text(16, 70, anchor="w", text=f"{dszov}  ·  {A['kor']}. kör", font=("P052", 11), fill="#f3e2b5")
        c.create_text(W - 90, 52, anchor="e", text=f"{ido_sz}\nIdőjárás: {IDOJARAS[jaras]}", font=("P052", 10, "bold"),
                      fill="white", justify="right")
        # házkupa mini-állás
        hp = A["hazpont"]
        mx = max(1, max(hp.values()))
        for i, h in enumerate(sorted(hp, key=lambda x: -hp[x])):
            y = 8 + i * 9
            c.create_rectangle(W * 0.38, y, W * 0.38 + 90 * max(0, hp[h]) / mx, y + 7, fill=HAZAK[h],
                               outline="white" if h == A["haz"] else "")
            c.create_text(W * 0.38 - 4, y + 4, anchor="e", text=f"{h[:4]} {hp[h]}", font=("P052", 7, "bold"), fill="white")
        c.create_text(W * 0.38 + 45, 46, text="Házkupa", font=("P052", 8, "italic"), fill="white")
        # eső / hó animáció
        self.cseppek = []
        if jaras in ("esos", "viharos", "havas"):
            for _ in range(40 if jaras != "havas" else 30):
                x, y = random.uniform(0, W), random.uniform(0, 96)
                if jaras == "havas":
                    i = c.create_oval(x, y, x + 3, y + 3, fill="white", outline="")
                else:
                    i = c.create_line(x, y, x - 2, y + 7, fill="#cfe0ff")
                self.cseppek.append([i, x, y])
            self.fc, self.fW, self.fj = c, W, jaras
            self.fejlec_anim()

    def fejlec_anim(self):
        c = self.fc
        if not c.winfo_exists():
            return
        for d in self.cseppek:
            if self.fj == "havas":
                d[2] += 1.2
                d[1] += random.uniform(-0.6, 0.6)
            else:
                d[2] += 6
                d[1] -= 1.5
            if d[2] > 96:
                d[2], d[1] = -5, random.uniform(0, self.fW)
            if self.fj == "havas":
                c.coords(d[0], d[1], d[2], d[1] + 3, d[2] + 3)
            else:
                c.coords(d[0], d[1], d[2], d[1] - 2, d[2] + 7)
        if self.fj == "viharos" and random.random() < 0.02:
            vill = c.create_line(self.fW * random.uniform(0.1, 0.9), 0, self.fW * 0.5, 50, fill="white", width=3)
            self.root.after(120, lambda: c.winfo_exists() and c.delete(vill))
        self.anim_id = self.root.after(60, self.fejlec_anim)

    # ================= ESEMÉNY-ILLUSZTRÁCIÓ =================
    def esemeny_kep(self, szulo, szoveg):
        c = tk.Canvas(szulo, width=96, height=96, bg="#f3e6c4", highlightthickness=2, highlightbackground=TINTA2)
        s = szoveg.lower()
        if "rejtély" in s or "🔍" in szoveg:
            c.create_oval(18, 14, 62, 58, outline=TINTA, width=5)
            c.create_line(55, 52, 82, 82, fill=TINTA, width=8)
            c.create_text(40, 36, text="?", font=("URW Bookman", 22, "bold"), fill=VOROS)
        elif "párbaj" in s or "corvin" in s:
            c.create_line(15, 80, 80, 15, fill="#6b4423", width=5)
            c.create_line(80, 80, 15, 15, fill="#6b4423", width=5)
            c.create_oval(10, 8, 26, 24, fill="#ff5a3c", outline="")
            c.create_oval(70, 8, 86, 24, fill="#c77dff", outline="")
        elif any(x in s for x in ("kviddics", "seprű", "meccs", "cikesz")):
            c.create_line(15, 75, 80, 25, fill="#8b5a2b", width=5)
            c.create_polygon(70, 20, 92, 8, 88, 34, fill="#d9b25a")
            c.create_oval(38, 30, 50, 42, fill="#ffd700", outline="#a08000")
            c.create_line(35, 36, 24, 28, fill="white", width=2)
            c.create_line(53, 36, 64, 28, fill="white", width=2)
        elif any(x in s for x in ("bájital", "üst", "főzet")):
            c.create_oval(20, 40, 76, 84, fill="#2a2a2a")
            c.create_oval(22, 36, 74, 50, fill="#5fd35f")
            for x, y in ((35, 28), (50, 20), (60, 30)):
                c.create_oval(x, y, x + 8, y + 8, outline="#5fd35f", width=2)
        elif any(x in s for x in ("könyv", "dolgozat", "vizsga", "rbf", "ravasz", "jegy", "házi")):
            c.create_polygon(10, 25, 48, 32, 48, 80, 10, 72, fill="#f8f0d8", outline=TINTA)
            c.create_polygon(86, 25, 48, 32, 48, 80, 86, 72, fill="#efe2c0", outline=TINTA)
            for i in range(4):
                c.create_line(16, 38 + i * 9, 42, 43 + i * 9, fill=TINTA2)
                c.create_line(54, 43 + i * 9, 80, 38 + i * 9, fill=TINTA2)
        elif any(x in s for x in ("rengeteg", "unikornis", "hippogriff", "sárkány", "kentaur", "thesztrál", "lény")):
            for x in (20, 48, 74):
                c.create_polygon(x - 16, 75, x + 16, 75, x, 18, fill="#2f5a2a")
                c.create_rectangle(x - 3, 75, x + 3, 88, fill="#5a3a22", width=0)
            c.create_oval(60, 12, 74, 26, fill="#fff6c0", outline="")
        elif any(x in s for x in ("karácsony", "hó", "tél")):
            c.create_polygon(48, 10, 20, 80, 76, 80, fill="#2f6b2a")
            c.create_text(48, 12, text="★", font=("P052", 16), fill="#ffd700")
            for x, y in ((35, 50), (60, 60), (45, 70), (55, 38)):
                c.create_oval(x, y, x + 7, y + 7, fill=random.choice(("#d02020", "#ffd700", "#3070ff")), outline="")
        elif any(x in s for x in ("levél", "bagoly", "posta", "üzenet")):
            c.create_rectangle(12, 30, 84, 78, fill="#f8f0d8", outline=TINTA, width=2)
            c.create_line(12, 30, 48, 58, 84, 30, fill=TINTA, width=2)
            c.create_oval(42, 50, 54, 62, fill=VOROS, outline="")
        elif "ritka" in s:
            for i in range(8):
                a = i * math.pi / 4
                c.create_line(48, 48, 48 + 40 * math.cos(a), 48 + 40 * math.sin(a), fill=ARANY, width=3)
            c.create_text(48, 48, text="✦", font=("P052", 30, "bold"), fill=VOROS)
        else:
            c.create_rectangle(0, 60, 96, 96, fill="#5a7a4a", width=0)
            for dx, mag in ((14, 40), (34, 56), (54, 46), (72, 34)):
                c.create_rectangle(dx, 70 - mag, dx + 14, 72, fill="#4a4060", width=0)
                c.create_polygon(dx - 2, 70 - mag, dx + 16, 70 - mag, dx + 7, 58 - mag, fill="#2a2040")
            c.create_text(80, 12, text="✦", font=("P052", 12), fill=ARANY)
        return c

    # ================= ESEMÉNYEK: új sorrend =================
    def esemeny_csomag(self, e):
        v = []
        for x in (MARDEKAR_V[e["id"]] if self.A["haz"] == "Mardekár" and e["id"] in MARDEKAR_V else e["v"]):
            felt = dict(x[2]) if len(x) > 2 else {}
            if isinstance(x[1].get("g", 0), int) and x[1].get("g", 0) < 0:
                felt["g"] = -x[1]["g"]
            v.append([x[0], copy.deepcopy(x[1]), felt])
        return {"sz": e["sz"], "v": v}

    def uj_esemeny(self):
        A = self.A
        ev, _, k = datum(A["kor"])
        ido = idoszak(k)
        # 1) lánc folytatása
        if A.get("lanc") and A["lanc"] in LANC:
            e = LANC[A["lanc"]]
            A["lanc"] = None
            return self.esemeny_csomag(e)
        # 2) fix, lore szerinti esemény
        fix = FIX.get((ev, k))
        if fix and fix["id"] not in A["volt"]:
            A["volt"].append(fix["id"])
            return self.esemeny_csomag(fix)
        # 3) visszatérő döntések
        for jel, kor0 in A["jelek"].items():
            kesl, e = JEL_ESEM[jel]
            if A["kor"] - kor0 >= kesl and e["id"] not in A["kesz_jel"] and ido == "tan":
                A["kesz_jel"].append(e["id"])
                return self.esemeny_csomag(e)
        # 4) évi rejtély
        r = REJTELYEK.get(ev)
        if r and ido == "tan" and k in REJTELY_KOROK:
            hanyadik = REJTELY_KOROK.index(k)
            sz = f"REJTÉLY: {r['cim']} ({hanyadik + 1}/4. nyom). " + (r["intro"] + " " if hanyadik == 0 else "") + \
                 "Egy újabb nyom bukkant fel valahol a kastélyban…"
            return {"sz": sz,
                    "v": [["Nyomozok!", {"nyom": hanyadik, "okos": 1}, {}], ["Most nem érek rá", {}, {}]]}
        if r and ido == "tan" and k == REJTELY_VADOLAS:
            nyomok = A["nyomok"].get(str(ev), [])
            sz = f"REJTÉLY: {r['cim']} – itt a döntés ideje! Ki a tettes? " + \
                 ("Amit tudsz: " + " | ".join(nyomok) if nyomok else "Nem gyűjtöttél nyomot… csak tippelhetsz.")
            return {"sz": sz, "v": [[f"Szerintem: {g}", {"vadol": i}, {}] for i, g in enumerate(r["gyanu"])]}
        # 4a) iskolaközi versenyhét
        if ido == "tan" and k == ISKOLAKOZI_KOR:
            return {"sz": "ISKOLAKÖZI VERSENYHÉT! Külföldi varázslóiskolák diákjai érkeznek, és a Roxfortnak bajnok kell. "
                          "Melyik versenyszámban képviseled az iskolát?",
                    "v": [["Párbaj ⚔", {"iskolakozi": "parbaj"}, {}],
                          ["Kviddics", {"iskolakozi": "kviddics"}, {"csapat": 1}],
                          ["Bájitalfőzés", {"iskolakozi": "bajital"}, {}],
                          ["Tudáskvíz", {"iskolakozi": "kviz"}, {}],
                          ["Csak szurkolok", {"boldog": 3}, {}]]}
        # 4b) iskolai párbajverseny (minden évben)
        if ido == "tan" and k == 14:
            return {"sz": "ISKOLAI PÁRBAJVERSENY! A Nagyteremben párbajpódiumot állítottak fel. Három forduló: "
                          "negyeddöntő, elődöntő, döntő – a győztes megkapja az Ezüst Pálca-kupát!",
                    "v": [["Benevezek! ⚔ (3 forduló)", {"parbajverseny": 1}, {}], ["Inkább szurkolok", {"boldog": 3}, {}]]}
        # 5) a titkos ellenség
        if ido == "tan" and k == ELLENSEG_KOR:
            if ev == 7:
                sz = f"{ELLENSEG}, a titkos ellenséged, a csata előtt a Nagyteremben vár rád. Eljött a VÉGSŐ PÁRBAJ!"
            else:
                sz = f"{ELLENSEG}, a titkos ellenséged, egész évben ellened szervezkedett. Most nyíltan párbajra hív!"
            return {"sz": sz, "v": [["Elfogadom! ⚔", {"parbaj": ELLENSEG}, {}],
                                    ["Kitérek előle", {"hirnev": -4, "boldog": -3}, {}]]}
        # 6) ritka nagy esemény
        if ido == "tan" and random.random() < 0.02:
            jo = [e for e in RITKA if e["id"] not in A["volt"]]
            if jo:
                e = random.choice(jo)
                A["volt"].append(e["id"])
                return self.esemeny_csomag(e)
        # 6b) rajtaütés a folyosón
        if ido == "tan" and random.random() < 0.08:
            jelolt = [n for n, p in A["diak"].items() if p <= -10 and n != ELLENSEG]
            tobbi = [n for n, (h, e) in DIAKOK.items() if e <= ev and A["diak"].get(n, 0) < 20 and n != ELLENSEG
                     and n not in jelolt]
            random.shuffle(tobbi)
            tamadok = (jelolt + tobbi)[:3]
            if len(tamadok) == 3:
                bar = sorted(((p, n) for n, p in A["diak"].items() if p >= 20), reverse=True)
                segit = [["Segítségért kiáltok", {"@" + bar[0][1]: 6, "hirnev": -1, "boldog": 2}, {}]] if bar else \
                        [["Segítségért kiáltok", {"esely": 40, "jo": {"okos": 1}, "rossz": {"egeszseg": -6}}, {}]]
                return {"sz": f"RAJTAÜTÉS! A sötét folyosón {tamadok[0]}, {tamadok[1]} és {tamadok[2]} körbevesz… "
                              "Pálcák a magasban!",
                        "v": [["Harcolok mindhárom ellen! ⚔", {"rajtautes": "|".join(tamadok)}, {}],
                              ["Elfutok", {"esely": 50, "jo": {"egeszseg": 1}, "rossz": {"egeszseg": -6, "hirnev": -2}}, {}]]
                             + segit}
        # 7) barátok és riválisok
        bar = [n for n, p in A["diak"].items() if p >= 20]
        riv = [n for n, p in A["diak"].items() if p <= -20 and n != ELLENSEG]
        if ido == "tan" and (bar or riv) and random.random() < 0.25:
            if len(bar) >= 2 and random.random() < 0.35:
                a, b = random.sample(bar, 2)
                sz, v = random.choice(KET_BARAT_T)

                def csere(h):
                    out = {}
                    for kk, vv in h.items():
                        kk2 = {"@a": "@" + a, "@b": "@" + b}.get(kk, kk)
                        out[kk2] = csere(vv) if isinstance(vv, dict) else vv
                    return out
                vv = []
                for t, h in v:
                    hh = csere(h)
                    vv.append([t.format(a=a, b=b), hh, {"g": -hh["g"]} if hh.get("g", 0) < 0 else {}])
                return {"sz": sz.format(a=a, b=b), "v": vv}
            if riv and (not bar or random.random() < 0.5):
                n, (sz, v) = random.choice(riv), random.choice(RIVAL_T)
            else:
                n, (sz, v) = random.choice(bar), random.choice(BARAT_T)
            return {"sz": sz.format(n=n),
                    "v": [[t, {(("@" + n) if kk == "@" else kk): (n if kk == "parbaj" else vv) for kk, vv in h.items()}, {}]
                          for t, h in v]}
        # 8) véletlen esemény (egy évben csak egyszer)
        jo = [e for e in ESEMENYEK if e["ev"][0] <= ev <= e["ev"][1] and (not e.get("haz") or A["haz"] in e["haz"]) and
              (e["ido"] == ido or (e["ido"] == "szunet" and ido in ("oszi", "teli", "tavaszi")))]
        friss = [e for e in jo if e["id"] not in A["volt"]]
        if not friss:
            return None
        hazas = [e for e in friss if e.get("haz")]          # a házad életéből gyakrabban jön esemény
        e = random.choice(hazas) if hazas and random.random() < 0.35 else random.choice(friss)
        A["volt"].append(e["id"])
        return self.esemeny_csomag(e)

    def rejtely_valasz(self, h):
        """Nyom és vádolás kezelése. Visszaad: extra szöveg."""
        A = self.A
        ev = self.ev()
        r = REJTELYEK.get(ev)
        sz = ""
        if "nyom" in h:
            i = h.pop("nyom")
            nyom = r["nyomok"][i]
            A["nyomok"].setdefault(str(ev), [])
            if nyom not in A["nyomok"][str(ev)]:
                A["nyomok"][str(ev)].append(nyom)
            sz = f" Nyom: {nyom}"
        if "vadol" in h:
            i = h.pop("vadol")
            if i == r["tettes"]:
                h.update({"hirnev": 15, "vp": 5, "okos": 5, "hp": 50})
                A["szamlalo"]["rejtely"] = A["szamlalo"].get("rejtely", 0) + 1
                self.hang("gyozelem")
                sz = f" ✔ IGAZAD VOLT! {r['gyanu'][i]} volt a tettes! Az egész iskola rólad beszél."
            else:
                h.update({"hirnev": -5, "boldog": -5})
                sz = f" ✖ Tévedtél… a tettes {r['gyanu'][r['tettes']]} volt."
        return sz

    # ================= HÁZKUPA, ÉRMEK, ELISMERÉSEK, RANG =================
    def eremek_ellenoriz(self):
        A = self.A
        ujak = []
        for eid, nev, leiras, felt in EREMEK:
            if eid not in A["eremek"]:
                try:
                    ok = felt(A)
                except Exception:
                    ok = False
                if ok:
                    A["eremek"].append(eid)
                    ujak.append(nev)
                    self.log(f"✦ ÚJ ÉREM: {nev}! ({leiras})")
                    A["hazpont"][A["haz"]] += 10
        if ujak:
            self.hang("erem")
            messagebox.showinfo("Új érem!", "✦ " + "\n✦ ".join(ujak) + "\n\n(+10 házpont mindegyikért)")

    def elismeres_ellenoriz(self):
        A = self.A
        ev = self.ev()
        tanar_map = {"Átváltoztatástan": "Minerva McGalagony", "Bűbájtan": "Filius Flitwick",
                     "Bájitaltan": "Perselus Piton" if ev <= 5 else "Horatius Lumpsluck",
                     "Sötét varázslatok kivédése": SVK_TANAR.get(ev), "Gyógynövénytan": "Pomona Bimba",
                     "Repülés": "Madam Hooch", "Csillagászat": "Aurora Sinistra", "Mágiatörténet": "Cuthbert Binns",
                     "Legendás lények gondozása": "Rubeus Hagrid" if ev >= 3 else "Silvanus Suettleburn",
                     "Rúnaismeret": "Bathsheda Babbling", "Számmisztika": "Septima Vector",
                     "Jóslástan": "Sybill Trelawney", "Mugliismeret": "Charity Burbage"}
        for t in aktiv_targyak(ev, A):
            kulcs = f"{ev}:{t}"
            if A["jegy"].get(t, 0) >= 85 and kulcs not in A["elismeres"]:
                A["elismeres"].append(kulcs)
                tanar = tanar_map.get(t, "Albus Dumbledore")
                h = {"hp": 20, "vp": 2, "hirnev": 2}
                if tanar in A["tanar"]:
                    h["#" + tanar] = 10
                self.hat(h)
                self.log(f"★ ELISMERÉS: {tanar} az egész osztály előtt megdicsért a Kiváló {t}-jegyedért! ({hat_szoveg(h)})")

    def hazkupa_vege(self):
        """Év végén kihirdetik a Házkupát. Visszaad: (győztes, szöveg)."""
        A = self.A
        hp = A["hazpont"]
        gy = max(hp, key=lambda h: hp[h])
        if gy == A["haz"]:
            self.hat({"boldog": 8, "hirnev": 5})
            A["szamlalo"]["hazkupa"] = A["szamlalo"].get("hazkupa", 0) + 1
            sz = f"A HÁZKUPÁT A(Z) {gy.upper()} NYERTE! A te házad! (+8 Boldogság, +5 Hírnév)"
        else:
            sz = f"A Házkupát a(z) {gy} nyerte. A te házad: {hp[A['haz']]} pont."
        self.log("🏆 ".replace("🏆 ", "✦ ") + sz)
        return gy, sz

    def rang_ellenoriz(self, ev):
        A = self.A
        bz = A["bizonyitvanyok"]
        atl = bz[-1]["atlag"] if bz else 4
        if ev == 5 and not A.get("rang") and A["s"]["hirnev"] >= 45 and (atl >= 4.5 or A["s"]["okos"] >= 60):
            A["rang"] = "Prefektus"
            self.hat({"hirnev": 5, "boldog": 5})
            self.log("✦ PREFEKTUS LETTÉL! Megkaptad a jelvényt. Új akció: folyosóügyelet (Tevékenység fül).")
        if ev == 7 and A.get("rang") == "Prefektus" and A["s"]["hirnev"] >= 70:
            A["rang"] = "Iskolaelső"
            self.hat({"hirnev": 10, "boldog": 5})
            self.log("✦ ISKOLAELSŐ LETTÉL! Ez a Roxfort legnagyobb diák-kitüntetése.")

    # ================= KALANDOK (Tevékenység fül) =================
    def kalandok_szakasz(self, p):
        A = self.A
        nincs = A["akcio"] <= 0
        all_ = "disabled" if nincs else "normal"
        self.szakasz(p, "Kalandok – minijátékok", "Mindegyik 1 akció. Izgalom garantálva!")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12, pady=2)
        for t, fn in (("⚗ Bájitalfőzés", self.bajital_jatek), ("🌲 Tiltott Rengeteg", self.rengeteg_jatek),
                      ("🌙 Éjszakai lopakodás", self.lopakodas_jatek)):
            self.gomb(r, t.replace("⚗ ", "").replace("🌲 ", "").replace("🌙 ", ""),
                      lambda fn=fn: self.akcio_jatek(fn), font=("URW Bookman", 11, "bold"), bg=VOROS, fg="#f3e2b5",
                      state=all_, padx=8).pack(side="left", padx=3)
        if A.get("rang"):
            self.gomb(p, f"{A['rang']}i folyosóügyelet (1 akció): +10 házpont, +2 Hírnév",
                      lambda: self.akcio(lambda: (self.hat({"hp": 10, "hirnev": 2}),
                                                  self.log("Folyosóügyelet: rendet tartottál. (+10 házpont, +2 Hírnév)"))),
                      font=("P052", 11), state=all_).pack(anchor="w", padx=14, pady=2)
        self.szakasz(p, "Titkos helyek", f"Felfedezve: {len(A['helyek'])}/{len(HELYEK)}. Eseményekből és kalandokból "
                                         "találhatsz újakat. Egy látogatás 1 akció.")
        for hid, (nev, leiras, h) in HELYEK.items():
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=12, pady=1)
            if hid in A["helyek"]:
                self.gomb(r, nev, lambda hid=hid: self.akcio(lambda: self.hely_latogat(hid)), font=("P052", 11),
                          width=30, anchor="w", state=all_).pack(side="left")
                self.cimke(r, "  " + leiras, KIS, TINTA2).pack(side="left")
            else:
                self.cimke(r, "  ? ? ?  (még nem fedezted fel)", KIS_D, "#a08f6a").pack(side="left")

    def hely_latogat(self, hid):
        self.hang("varazslat")
        nev, _, h = HELYEK[hid]
        h = dict(h)
        if hid == "tiltott" and random.random() < 0.2:
            h = {"hirnev": -3, "hp": -10}
            self.hat(h)
            self.log(f"Lebuktál a tiltott részlegben! ({hat_szoveg(h)})")
            return
        self.hat(h)
        self.log(f"Meglátogattad: {nev}. ({hat_szoveg(h)})")

    # ================= BÁJITALFŐZÉS =================
    def bajital_jatek(self, vissza=None):
        self.torol()
        ev = self.ev()
        lehet = [b for b in BAJITALOK if b[1] <= ev]
        nev, _, recept = lehet[-1] if random.random() < 0.6 else random.choice(lehet)
        self.cimke(self.lap, f"Bájitalfőzés: {nev}", FEJ, VOROS).pack()
        self.cimke(self.lap, "Dobd bele a hozzávalókat a RECEPT SORRENDJÉBEN, amikor a hőmérő mutatója a ZÖLD sávban van! "
                             "Két hiba = robbanás!", KIS_D, TINTA2, wraplength=780).pack()
        c = tk.Canvas(self.lap, height=300, bg="#241a14", highlightthickness=0)
        c.pack(fill="x", pady=4)
        self.root.update_idletasks()
        W = c.winfo_width() if c.winfo_width() > 300 else 800
        for i in range(0, int(W), 60):                       # pince-téglák
            for j in range(0, 300, 30):
                c.create_rectangle(i + (30 if (j // 30) % 2 else 0), j, i + 58 + (30 if (j // 30) % 2 else 0), j + 28,
                                   fill="#3a2a20", outline="#2a1e16")
        c.create_rectangle(20, 20, 230, 280, fill="#f3e6c4", outline=ARANY, width=3)
        c.create_text(125, 40, text="Recept", font=("Z003", 22), fill=TINTA)
        self.bj_sorok = []
        for i, h in enumerate(recept):
            self.bj_sorok.append(c.create_text(40, 75 + i * 34, anchor="w", text=f"{i + 1}. {h}", font=("P052", 12),
                                               fill=TINTA))
        cx = W / 2 + 40
        c.create_polygon(cx - 90, 250, cx + 90, 250, cx + 70, 290, cx - 70, 290, fill="#555", outline="")   # tűz alatt
        for i in range(6):
            c.create_polygon(cx - 60 + i * 24, 290, cx - 48 + i * 24, 255, cx - 36 + i * 24, 290, fill="#ff8a20")
        c.create_oval(cx - 100, 120, cx + 100, 270, fill="#1e1e1e", outline="#555", width=3)
        self.bj_le = c.create_oval(cx - 92, 125, cx + 92, 165, fill="#4a8a4a", outline="")
        # hőmérő
        hx = W - 110
        c.create_rectangle(hx, 40, hx + 30, 260, fill="#ddd", outline="#888")
        self.bj_zold = [0.45, 0.65]
        c.create_rectangle(hx, 260 - 220 * self.bj_zold[1], hx + 30, 260 - 220 * self.bj_zold[0], fill="#5fd35f", width=0)
        self.bj_mutato = c.create_rectangle(hx - 8, 0, hx + 38, 4, fill=VOROS, width=0)
        c.create_text(hx + 15, 275, text="Hőfok", font=("P052", 10, "bold"), fill="#f3e2b5")
        self.bj_szoveg = c.create_text(cx, 100, text="Kezdheted!", font=("P052", 13, "bold"), fill="#f3e2b5")
        self.bj = {"c": c, "recept": recept, "i": 0, "hiba": 0, "minoseg": 100, "t": 0.0, "hx": hx, "cx": cx,
                   "vege": False, "nev": nev, "buborek": [], "vissza": vissza}
        g = tk.Frame(self.lap, bg=PAPIR)
        g.pack(fill="x")
        polc = list(set(recept) | set(random.sample(HOZZAVALOK, min(len(HOZZAVALOK), 9 - len(recept)))))
        random.shuffle(polc)
        for i, h in enumerate(polc):
            tk.Button(g, text=h, command=lambda h=h: self.bj_dob(h), font=("P052", 10, "bold"), bg=PAPIR2, fg=TINTA,
                      activebackground=ARANY, relief="ridge", bd=2, cursor="hand2").grid(row=i // 5, column=i % 5,
                                                                                         sticky="we", padx=2, pady=2)
            g.columnconfigure(i % 5, weight=1)
        self.bj_tick()

    def bj_tick(self):
        bj = self.bj
        if bj["vege"]:
            return
        c = bj["c"]
        bj["t"] += 0.06 + 0.01 * bj["i"]
        poz = (math.sin(bj["t"] * 2.2) + 1) / 2
        bj["poz"] = poz
        y = 260 - 220 * poz
        c.coords(self.bj_mutato, bj["hx"] - 8, y - 2, bj["hx"] + 38, y + 2)
        if random.random() < 0.5:
            x = bj["cx"] + random.uniform(-70, 70)
            i = c.create_oval(x, 140, x + 8, 148, outline=c.itemcget(self.bj_le, "fill"), width=2)
            bj["buborek"].append([i, 0])
        for b in bj["buborek"][:]:
            b[1] += 1
            c.move(b[0], random.uniform(-1, 1), -2)
            if b[1] > 18:
                c.delete(b[0])
                bj["buborek"].remove(b)
        self.anim_id = self.root.after(40, self.bj_tick)

    def bj_dob(self, h):
        bj = self.bj
        if bj["vege"]:
            return
        c = bj["c"]
        jo_h = h == bj["recept"][bj["i"]]
        self.hang("buborek" if jo_h else "hiba")
        jo_ho = self.bj_zold[0] <= bj["poz"] <= self.bj_zold[1]
        if not jo_h:
            bj["hiba"] += 1
            bj["minoseg"] -= 35
            c.itemconfigure(self.bj_le, fill="#8a4a8a")
            c.itemconfigure(self.bj_szoveg, text=f"Rossz hozzávaló! ({h}) A főzet bugyborékol…")
        else:
            if not jo_ho:
                bj["minoseg"] -= 12
                c.itemconfigure(self.bj_szoveg, text=f"{h} – jó, de rossz hőfokon! (-12%)")
            else:
                c.itemconfigure(self.bj_szoveg, text=f"{h} – tökéletes!")
            c.itemconfigure(self.bj_sorok[bj["i"]], fill=ZOLD2, text="✔ " + c.itemcget(self.bj_sorok[bj["i"]], "text"))
            bj["i"] += 1
            szinek = ["#4a8a4a", "#3a7aa8", "#a85a3a", "#c0a030", "#d8d8f0", "#ffd700"]
            c.itemconfigure(self.bj_le, fill=szinek[min(bj["i"], len(szinek) - 1)])
        if bj["hiba"] >= 2:
            return self.bj_vege(robbant=True)
        if bj["i"] >= len(bj["recept"]):
            return self.bj_vege(robbant=False)

    def bj_vege(self, robbant):
        bj = self.bj
        self.szamol("kaland")
        bj["vege"] = True
        c = bj["c"]
        A = self.A
        W = c.winfo_width() or 800
        self.hang("robbanas" if robbant else "jo")
        if robbant:
            for _ in range(40):
                x, y = bj["cx"] + random.uniform(-120, 120), 150 + random.uniform(-100, 80)
                r = random.uniform(5, 25)
                c.create_oval(x - r, y - r, x + r, y + r, fill=random.choice(("#ff8a20", "#ffd36b", "#555", "#8a4a8a")), outline="")
            h = {"egeszseg": -6, "j:Bájitaltan": -3, "boldog": -2}
            cim = "BUMM! Felrobbant az üst!"
        else:
            q = max(0, bj["minoseg"])
            h = {"j:Bájitaltan": (q - 40) // 6, "okos": q // 25, "g": q // 30}
            if q >= 90:
                A["szamlalo"]["bajital90"] = A["szamlalo"].get("bajital90", 0) + 1
                h["hp"] = 10
            cim = f"Elkészült: {bj['nev']} – minőség: {q}%"
        h = {k: v for k, v in h.items() if v}
        c.create_rectangle(W / 2 - 230, 110, W / 2 + 230, 220, fill=PAPIR, outline=ARANY, width=4)
        c.create_text(W / 2, 140, text=cim, font=("URW Bookman", 15, "bold"), fill=VOROS if robbant else ZOLD2)
        c.create_text(W / 2, 170, text=hat_szoveg(h), font=KIS, fill=TINTA)

        q_vegso = 0 if robbant else max(0, bj["minoseg"])

        def tovabb():
            self.hat(h)
            self.log(f"Bájitalfőzés – {cim} ({hat_szoveg(h)})")
            self.ment()
            if bj["vissza"]:
                return bj["vissza"](q_vegso)
            self.fo()
        c.create_window(W / 2, 200, window=self.gomb(self.lap, "Tovább  ➜", tovabb, bg=VOROS, fg="#f3e2b5", font=FEJ2))

    # ================= TILTOTT RENGETEG =================
    def rengeteg_jatek(self):
        self.torol()
        self.cimke(self.lap, "A Tiltott Rengeteg", FEJ, VOROS).pack()
        self.cimke(self.lap, "Lépj a nyilakkal (vagy a billentyűzet nyílbillentyűivel)! A fáklyád 14 lépésig ég. "
                             "Bármikor visszamehetsz Hagrid kunyhójához.", KIS_D, TINTA2, wraplength=780).pack()
        OSZ, SOR, M = 10, 6, 56
        c = tk.Canvas(self.lap, width=OSZ * M, height=SOR * M, bg="#0c140c", highlightthickness=2, highlightbackground=TINTA2)
        c.pack(pady=4)
        tipusok = (["ures"] * 45 + ["noveny"] * 12 + ["kincs"] * 8 + ["unikornis"] * 4 + ["akromantula"] * 6 +
                   ["kentaur"] * 4 + ["farkas"] * 5 + ["targy"] * 3 + ["tisztas"] * 2 + ["bowtruckle"] * 4)
        terkep = {(x, y): random.choice(tipusok) for x in range(OSZ) for y in range(SOR)}
        terkep[(0, SOR - 1)] = "kunyho"
        self.rg = {"c": c, "M": M, "OSZ": OSZ, "SOR": SOR, "t": terkep, "x": 0, "y": SOR - 1, "lepes": 14,
                   "lat": {(0, SOR - 1)}, "h": {}, "naplo": []}
        f = tk.Frame(self.lap, bg=PAPIR)
        f.pack()
        for t, dx, dy in (("◀", -1, 0), ("▲", 0, -1), ("▼", 0, 1), ("▶", 1, 0)):
            self.gomb(f, t, lambda dx=dx, dy=dy: self.rg_lep(dx, dy), font=("P052", 14, "bold"), width=3).pack(side="left", padx=2)
        self.gomb(f, "Visszamegyek", self.rg_vege, bg=VOROS, fg="#f3e2b5", font=FEJ2).pack(side="left", padx=10)
        self.rg_info = self.cimke(self.lap, "", KIS, TINTA, wraplength=780, justify="left")
        self.rg_info.pack()
        for k, (dx, dy) in (("<Left>", (-1, 0)), ("<Right>", (1, 0)), ("<Up>", (0, -1)), ("<Down>", (0, 1))):
            self.root.bind(k, lambda e, dx=dx, dy=dy: self.rg_lep(dx, dy))
        self.rg_rajz()

    def rg_rajz(self):
        rg = self.rg
        c, M = rg["c"], rg["M"]
        c.delete("all")
        ikon = {"noveny": ("♣", "#7fdc6f"), "kincs": ("◆", "#ffd700"), "unikornis": ("✦", "#ffffff"),
                "akromantula": ("✳", "#d04030"), "kentaur": ("♞", "#d9b25a"), "farkas": ("W", "#aaaaaa"),
                "targy": ("?", "#7fc8ff"), "tisztas": ("❀", "#ffb0e0"), "kunyho": ("⌂", "#d9b25a"),
                "bowtruckle": ("ᛉ", "#9fd48a"), "ures": ("", "")}
        for (x, y), t in rg["t"].items():
            x0, y0 = x * M, y * M
            if (x, y) in rg["lat"]:
                c.create_rectangle(x0, y0, x0 + M, y0 + M, fill="#1f3a1f", outline="#2a4a2a")
                for i in range(2):
                    tx, ty = x0 + 10 + i * 30, y0 + 12 + (i * 17) % 20
                    c.create_polygon(tx, ty + 22, tx + 14, ty + 22, tx + 7, ty, fill="#2f5a2a")
                s, sz = ikon.get(t, ("", ""))
                if s:
                    c.create_text(x0 + M / 2, y0 + M / 2, text=s, font=("DejaVu Sans", 20, "bold"), fill=sz)
            else:
                c.create_rectangle(x0, y0, x0 + M, y0 + M, fill="#070b07", outline="#0f170f")
        px, py = rg["x"] * M + M / 2, rg["y"] * M + M / 2
        c.create_oval(px - 40, py - 40, px + 40, py + 40, outline="#ffcc55", width=1, dash=(3, 4))
        c.create_oval(px - 12, py - 12, px + 12, py + 12, fill=HAZAK[self.A["haz"]], outline=ARANY, width=3)
        c.create_text(rg["OSZ"] * M - 8, 12, anchor="e", text=f"Fáklya: {rg['lepes']} lépés", font=("P052", 11, "bold"),
                      fill="#ffcc55")

    def rg_lep(self, dx, dy):
        rg = self.rg
        if rg.get("vege"):
            return
        nx, ny = rg["x"] + dx, rg["y"] + dy
        if not (0 <= nx < rg["OSZ"] and 0 <= ny < rg["SOR"]):
            return
        rg["x"], rg["y"] = nx, ny
        rg["lepes"] -= 1
        uj = (nx, ny) not in rg["lat"]
        rg["lat"].add((nx, ny))
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (nx + ddx, ny + ddy) in rg["t"] and random.random() < 0.3:
                rg["lat"].add((nx + ddx, ny + ddy))
        t = rg["t"][(nx, ny)]
        uzenet = "Csend… csak a fák suttognak."
        if uj or t in ("unikornis",):
            hat = {"noveny": ({"okos": 2, "j:Gyógynövénytan": 3}, "Ritka gyógynövényt szedtél!"),
                   "kincs": ({"g": random.randint(2, 6)}, "Elveszett galleonokat találtál egy fa tövében!"),
                   "unikornis": ({"boldog": 6, "varazs": 3}, "Egy unikornis! Egy pillanatig rád néz, aztán eltűnik."),
                   "akromantula": ({"egeszseg": -8}, "Egy akromantula! Alig tudtál elmenekülni."),
                   "kentaur": ({"okos": 4}, "Egy kentaur jóslatot mond a csillagokról."),
                   "farkas": ({"egeszseg": -6}, "Egy vérfarkas üvöltése… elestél menekülés közben."),
                   "targy": ({"vp": 2}, "Egy régi, varázserejű tárgyat találtál!"),
                   "tisztas": ({"boldog": 4, "hely": "tisztas"}, "Felfedeztél egy rejtett, csodás tisztást!"),
                   "bowtruckle": ({"varazs": 2, "j:Legendás lények gondozása": 3}, "Egy pálcafa-őr (bowtruckle) integet neked."),
                   }.get(t)
            if hat:
                h, uzenet = hat
                for k, v in h.items():
                    rg["h"][k] = (rg["h"].get(k, 0) + v) if isinstance(v, int) else v
                rg["t"][(nx, ny)] = "ures" if t not in ("tisztas",) else t
        self.rg_info.configure(text=f"{uzenet}   Eddig: {hat_szoveg(rg['h']) or 'semmi'}")
        self.rg_rajz()
        if self.A["s"]["egeszseg"] + rg["h"].get("egeszseg", 0) <= 5:
            self.rg_info.configure(text="Túl gyenge vagy, Hagrid talál rád és visszavisz…")
            return self.rg_vege()
        if rg["lepes"] <= 0:
            rg["h"]["hirnev"] = rg["h"].get("hirnev", 0) - 2
            rg["h"]["hp"] = rg["h"].get("hp", 0) - 10
            self.rg_info.configure(text="Kialudt a fáklyád! Hagrid talál rád a sötétben, és visszakísér (lebuktál).")
            return self.rg_vege()

    def rg_vege(self):
        rg = self.rg
        if rg.get("vege"):
            return
        self.szamol("kaland")
        rg["vege"] = True
        h = rg["h"]
        self.A["szamlalo"]["rengeteg"] = self.A["szamlalo"].get("rengeteg", 0) + 1
        for k in ("<Left>", "<Right>", "<Up>", "<Down>"):
            self.root.unbind(k)
        self.hat(h)
        self.log(f"Kaland a Tiltott Rengetegben. ({hat_szoveg(h) or 'semmi különös'})")
        self.ment()
        self.anim_id = self.root.after(900, self.fo)

    # ================= ÉJSZAKAI LOPAKODÁS =================
    LOPAK_FAL = {(2, 1), (2, 2), (2, 4), (2, 5), (5, 0), (5, 1), (5, 3), (5, 4), (8, 2), (8, 3), (8, 5), (8, 6)}

    def lopakodas_jatek(self):
        self.torol()
        A = self.A
        self.cimke(self.lap, "Éjszakai lopakodás a tiltott részlegig", FEJ, VOROS).pack()
        kiab = "kiabrand" in A["varazs"]
        self.cimke(self.lap, "Juss el a könyvhöz (jobb felső sarok) úgy, hogy Frics (lámpás, 2 mezőre lát) és Mrs. Norris "
                             "(1 mezőre lát) ne vegyen észre! Nyilakkal vagy a billentyűzettel lépj. "
                             + ("A Kiábrándító bűbáj miatt csak közvetlen közelről látnak!" if kiab else
                                "Tipp: a Kiábrándító bűbáj (3. év) sokat segít."), KIS_D, TINTA2, wraplength=780).pack()
        OSZ, SOR, M = 11, 7, 54
        c = tk.Canvas(self.lap, width=OSZ * M, height=SOR * M, bg="#141020", highlightthickness=2, highlightbackground=TINTA2)
        c.pack(pady=4)
        frics_ut = [(x, 3) for x in range(0, 11) if (x, 3) not in self.LOPAK_FAL]
        frics_ut = frics_ut + frics_ut[-2:0:-1]
        norris_ut = [(6, y) for y in range(0, 7)]
        norris_ut = norris_ut + norris_ut[-2:0:-1]
        self.lp = {"c": c, "M": M, "OSZ": OSZ, "SOR": SOR, "x": 0, "y": 6, "cel": (10, 0), "lepes": 0,
                   "fu": frics_ut, "nu": norris_ut, "fi": 4, "ni": 0, "kiab": kiab, "vege": False}
        f = tk.Frame(self.lap, bg=PAPIR)
        f.pack()
        for t, dx, dy in (("◀", -1, 0), ("▲", 0, -1), ("▼", 0, 1), ("▶", 1, 0), ("Várok", 0, 0)):
            self.gomb(f, t, lambda dx=dx, dy=dy: self.lp_lep(dx, dy), font=("P052", 13, "bold"), width=5).pack(side="left", padx=2)
        self.gomb(f, "Feladom", lambda: self.lp_vege(False, "Visszaosontál az ágyadba."), bg=VOROS, fg="#f3e2b5",
                  font=FEJ2).pack(side="left", padx=10)
        self.lp_info = self.cimke(self.lap, "Csend van… csak a festmények horkolnak.", KIS, TINTA)
        self.lp_info.pack()
        for k, (dx, dy) in (("<Left>", (-1, 0)), ("<Right>", (1, 0)), ("<Up>", (0, -1)), ("<Down>", (0, 1))):
            self.root.bind(k, lambda e, dx=dx, dy=dy: self.lp_lep(dx, dy))
        self.lp_rajz()

    def lp_latja(self, gx, gy, tav):
        lp = self.lp
        if lp["kiab"]:
            tav = max(0, tav - 1)
        return abs(gx - lp["x"]) + abs(gy - lp["y"]) <= tav

    def lp_rajz(self):
        lp = self.lp
        c, M = lp["c"], lp["M"]
        c.delete("all")
        fx, fy = lp["fu"][lp["fi"]]
        nx, ny = lp["nu"][lp["ni"]]
        ft = 1 if lp["kiab"] else 2
        nt = 0 if lp["kiab"] else 1
        for x in range(lp["OSZ"]):
            for y in range(lp["SOR"]):
                x0, y0 = x * M, y * M
                if (x, y) in self.LOPAK_FAL:
                    c.create_rectangle(x0, y0, x0 + M, y0 + M, fill="#4a4458", outline="#2a2438")
                    c.create_line(x0, y0 + M / 2, x0 + M, y0 + M / 2, fill="#2a2438")
                    continue
                veszely = abs(x - fx) + abs(y - fy) <= ft or abs(x - nx) + abs(y - ny) <= nt
                c.create_rectangle(x0, y0, x0 + M, y0 + M, fill="#4a2a20" if veszely else "#221c30", outline="#181424")
        cx, cy = lp["cel"]
        c.create_text(cx * M + M / 2, cy * M + M / 2, text="📕".replace("📕", "▣"), font=("P052", 24, "bold"), fill="#ffd700")
        c.create_oval(fx * M + 8, fy * M + 8, fx * M + M - 8, fy * M + M - 8, fill="#8a7a5a", outline="#ffcc55", width=3)
        c.create_text(fx * M + M / 2, fy * M + M / 2, text="F", font=("URW Bookman", 14, "bold"), fill="black")
        c.create_polygon(nx * M + 14, ny * M + 40, nx * M + 40, ny * M + 40, nx * M + 40, ny * M + 18, nx * M + 34, ny * M + 10,
                         nx * M + 30, ny * M + 18, nx * M + 22, ny * M + 18, nx * M + 18, ny * M + 10, nx * M + 14, ny * M + 18,
                         fill="#6a6a6a", outline="#ffcc55")
        px, py = lp["x"] * M + M / 2, lp["y"] * M + M / 2
        c.create_oval(px - 13, py - 13, px + 13, py + 13, fill=HAZAK[self.A["haz"]],
                      outline="#9fd4ff" if lp["kiab"] else ARANY, width=3, stipple="gray50" if lp["kiab"] else "")

    def lp_lep(self, dx, dy):
        lp = self.lp
        if lp["vege"]:
            return
        nx, ny = lp["x"] + dx, lp["y"] + dy
        if not (0 <= nx < lp["OSZ"] and 0 <= ny < lp["SOR"]) or (nx, ny) in self.LOPAK_FAL:
            return
        lp["x"], lp["y"] = nx, ny
        lp["lepes"] += 1
        lp["fi"] = (lp["fi"] + 1) % len(lp["fu"])
        lp["ni"] = (lp["ni"] + 1) % len(lp["nu"])
        self.lp_rajz()
        fx, fy = lp["fu"][lp["fi"]]
        nx2, ny2 = lp["nu"][lp["ni"]]
        if self.lp_latja(fx, fy, 2):
            return self.lp_vege(False, "Frics lámpása rád vetül: „MEGVAGY!” Büntetőmunka!", True)
        if self.lp_latja(nx2, ny2, 1):
            return self.lp_vege(False, "Mrs. Norris nyávogni kezd… és már jön is Frics! Lebuktál!", True)
        if (lp["x"], lp["y"]) == lp["cel"]:
            return self.lp_vege(True, "Sikerült! Elérted a tiltott részleget, és elolvastad a titkos könyvet!")
        if lp["lepes"] >= 40:
            return self.lp_vege(False, "Hajnalodik… vissza kell menned az ágyadba.")
        self.lp_info.configure(text=f"Lépések: {lp['lepes']}/40")

    def lp_vege(self, siker, uzenet, lebukott=False):
        lp = self.lp
        self.szamol("kaland")
        lp["vege"] = True
        for k in ("<Left>", "<Right>", "<Up>", "<Down>"):
            self.root.unbind(k)
        if siker:
            h = {"okos": 4, "varazs": 4, "vp": 2, "hely": "tiltott"}
            self.A["szamlalo"]["lopak"] = self.A["szamlalo"].get("lopak", 0) + 1
        elif lebukott:
            h = {"hirnev": -4, "hp": -20, "egeszseg": -2}
        else:
            h = {}
        self.lp_info.configure(text=uzenet)
        self.hat(h)
        self.log(f"Éjszakai lopakodás: {uzenet}" + (f" ({hat_szoveg(h)})" if h else ""))
        self.ment()
        self.anim_id = self.root.after(1600, self.fo)

    # ================= ÉV VÉGI VIZSGA (kvíz, időzítővel) =================
    def vizsga_kviz(self, vissza, verseny=False):
        self.torol()
        ev = self.ev()
        nev = "Iskolaközi tudáskvíz" if verseny else {5: "RBF-vizsgák", 7: "RAVASZ-vizsgák"}.get(ev, "Év végi vizsgák")
        self.cimke(self.lap, f"✒ {nev} – {ev}. évfolyam", ("Z003", 30)).pack()
        self.cimke(self.lap, "6 kérdés, nyugodtan gondolkodhatsz. " + ("Legalább 4 jó válasz kell a győzelemhez!" if verseny else
                                                    "A jó válaszok javítják a jegyeidet és házpontot érnek!"),
                   KIS_D, TINTA2).pack()
        self.kv_ = {"kerdesek": random.sample(KVIZ, 6), "i": 0, "jo": 0, "vissza": vissza, "var": False, "verseny": verseny}
        self.kv_keret = tk.Frame(self.lap, bg=PAPIR)
        self.kv_keret.pack(fill="both", expand=True, pady=10)
        self.kv_kerdes()

    def kv_kerdes(self):
        k = self.kv_
        if not self.kv_keret.winfo_exists():
            return
        for w in self.kv_keret.winfo_children():
            w.destroy()
        if k["i"] >= len(k["kerdesek"]):
            return self.kv_vege()
        q, valasz = k["kerdesek"][k["i"]]
        lap = tk.Frame(self.kv_keret, bg="#f3e6c4", padx=20, pady=14, highlightthickness=3, highlightbackground=ARANY)
        lap.pack(fill="x", padx=30)
        self.cimke(lap, f"{k['i'] + 1}. kérdés", FEJ2, TINTA2).pack(anchor="w")
        self.cimke(lap, q, ("URW Bookman", 15, "bold"), wraplength=700, justify="left").pack(anchor="w", pady=6)
        opciok = list(valasz)
        random.shuffle(opciok)
        g = tk.Frame(lap, bg="#f3e6c4")
        g.pack(fill="x")
        k["gombok"] = []
        for i, o in enumerate(opciok):
            b = tk.Button(g, text=o, command=lambda o=o: self.kv_valasz(o), font=("P052", 12, "bold"), bg=PAPIR2, fg=TINTA,
                          activebackground=ARANY, relief="ridge", bd=2, cursor="hand2", wraplength=320, pady=8)
            b.grid(row=i // 2, column=i % 2, sticky="we", padx=4, pady=4)
            g.columnconfigure(i % 2, weight=1)
            k["gombok"].append((b, o))
        k["info"] = self.cimke(lap, f"Eddig jó válasz: {k['jo']}/{k['i']}", KIS, TINTA2)
        k["info"].pack(anchor="w")
        k["jo_v"] = valasz[0]
        k["start"] = time.time()
        k["var"] = True

    def kv_ora(self):
        k = self.kv_
        if not k["var"]:
            return
        maradt = 12 - (time.time() - k["start"])
        c = k["ora"]
        if not c.winfo_exists():
            return
        c.delete("all")
        w = c.winfo_width() or 600
        c.create_rectangle(0, 0, w * max(0, maradt) / 12, 14, fill=ARANY if maradt > 4 else VOROS, width=0)
        if maradt <= 0:
            return self.kv_valasz(None)
        self.anim_id = self.root.after(80, self.kv_ora)

    def kv_valasz(self, o):
        k = self.kv_
        if not k["var"]:
            return
        k["var"] = False
        jo = o == k["jo_v"]
        self.hang("jo" if jo else "hiba")
        if jo:
            k["jo"] += 1
        for b, oo in k["gombok"]:
            b.configure(state="disabled", disabledforeground="white" if oo == k["jo_v"] or oo == o else "#8a7a5a",
                        bg=ZOLD2 if oo == k["jo_v"] else (VOROS if oo == o else PAPIR2))
        k["info"].configure(text=("✔ Helyes!" if jo else ("✖ Lejárt az idő!" if o is None else "✖ Rossz válasz!")) +
                                 f"   A jó válasz: {k['jo_v']}")
        k["i"] += 1
        self.anim_id = self.root.after(1300, self.kv_kerdes)

    def kv_vege(self):
        k = self.kv_
        A = self.A
        jo = k["jo"]
        if k.get("verseny"):
            lap = tk.Frame(self.kv_keret, bg="#f3e6c4", padx=20, pady=20, highlightthickness=3, highlightbackground=ARANY)
            lap.pack(fill="x", padx=30)
            self.cimke(lap, f"{jo}/6", ("URW Bookman", 40, "bold"), ZOLD2 if jo >= 4 else VOROS).pack()
            self.gomb(lap, "Tovább  ➜", lambda: k["vissza"](jo), bg=VOROS, fg="#f3e2b5", font=FEJ2, padx=20).pack()
            return
        d = (jo - 3) * 3
        h = {"hp": jo * 5}
        if jo >= 5:
            h["hirnev"] = 3
        for t in aktiv_targyak(self.ev(), self.A):
            A["jegy"][t] = max(0, min(100, A["jegy"].get(t, 50) + d))
        self.hat(h)
        self.elismeres_ellenoriz()
        sz = f"Vizsga: {jo}/6 jó válasz. Minden jegyed {'+' if d >= 0 else ''}{d} pont. ({hat_szoveg(h)})"
        self.log(sz)
        self.ment()
        lap = tk.Frame(self.kv_keret, bg="#f3e6c4", padx=20, pady=20, highlightthickness=3, highlightbackground=ARANY)
        lap.pack(fill="x", padx=30)
        self.cimke(lap, f"{jo}/6", ("URW Bookman", 40, "bold"), ZOLD2 if jo >= 4 else VOROS).pack()
        self.cimke(lap, sz, SZOV, wraplength=680).pack(pady=6)
        self.gomb(lap, "Tovább  ➜", k["vissza"], bg=VOROS, fg="#f3e2b5", font=FEJ2, padx=20).pack()

    # ================= BEFEJEZÉS (7. év után) =================
    def befejezes(self, vissza):
        self.torol()
        A = self.A
        s = A["s"]
        sz = A["szamlalo"]
        jegy_ = A["jegy"]
        pont = {
            "auror": s["varazs"] + s["hirnev"] / 2 + sz.get("parbaj", 0) * 3 + sz.get("corvin", 0) * 10,
            "bajitalmester": jegy_.get("Bájitaltan", 50) + s["okos"] / 2 + sz.get("bajital90", 0) * 8,
            "tanar": sum(A["tanar"].values()) / max(1, len(A["tanar"])) + s["okos"] / 2 + len(A["elismeres"]) * 3,
            "kviddics": A["kviddics"]["ugyes"] + (30 if A["kviddics"]["szerep"] in POSZTOK else 0) + sz.get("meccs", 0) * 4,
            "iro": A["konyvek"] * 45 + s["okos"] / 3,
            "miniszter": s["hirnev"] + (30 if A.get("rang") == "Iskolaelső" else 15 if A.get("rang") else 0),
            "gyogyito": (s["egeszseg"] + s["boldog"]) / 2 + jegy_.get("Gyógynövénytan", 50) / 2,
        }
        vegso = max(pont, key=lambda x: pont[x])
        if A["haz"] == "Mardekár" and "7" in A["fokusz"]["kesz"]:
            vegso = "sotet"
        cim, leiras = BEFEJEZESEK[vegso]
        A["befejezes"] = vegso
        self.log(f"✦ A ROXFORTI ÉVEK VÉGE. Utad: {cim}. {leiras}")
        self.ment()
        c = tk.Canvas(self.lap, bg="#120e24", highlightthickness=0)
        c.pack(fill="both", expand=True)
        self.root.update_idletasks()
        W, H = max(700, c.winfo_width()), max(520, c.winfo_height())
        for _ in range(120):
            x, y = random.uniform(0, W), random.uniform(0, H)
            c.create_oval(x, y, x + 2, y + 2, fill=random.choice(("#ffffff", "#ffd36b", "#cfc6ff")), outline="")
        c.create_rectangle(W / 2 - 330, 40, W / 2 + 330, H - 40, fill="#f3e6c4", outline=ARANY, width=5)
        c.create_text(W / 2, 85, text="Hét év a Roxfortban", font=("Z003", 34), fill=TINTA)
        c.create_text(W / 2, 130, text=f"{A['nev']} – {A['haz']}" + (f" – {A['rang']}" if A.get("rang") else ""),
                      font=("URW Bookman", 14, "bold"), fill=TINTA2)
        c.create_text(W / 2, 195, text=cim, font=("URW Bookman", 30, "bold"), fill=VOROS)
        c.create_text(W / 2, 250, text=leiras, font=("P052", 14, "italic"), fill=TINTA, width=560, justify="center")
        osszeg = (f"Érmek: {len(A['eremek'])}/{len(EREMEK)}   ·   Megfejtett rejtélyek: {sz.get('rejtely', 0)}   ·   "
                  f"Megnyert párbajok: {sz.get('parbaj', 0)}   ·   Házkupák: {sz.get('hazkupa', 0)}\n"
                  f"Varázslatok: {len(A['varazs'])}   ·   Fókuszok: {len(A['fokusz']['kesz']) + len(A['fokusz2']['kesz'])}   ·   "
                  f"Könyvek: {A['konyvek']}   ·   Barátok: {sum(1 for v in A['diak'].values() if v >= 20)}")
        c.create_text(W / 2, 330, text=osszeg, font=("P052", 11), fill=TINTA2, width=600, justify="center")
        c.create_window(W / 2 - 110, H - 90, window=self.gomb(self.lap, "Tovább játszom", vissza, bg=TINTA, fg=PAPIR, font=FEJ2))
        c.create_window(W / 2 + 110, H - 90, window=self.gomb(self.lap, "Új élet kezdése", self.kezdo, bg=VOROS,
                                                              fg="#f3e2b5", font=FEJ2))

    def lancolat(self, lepesek):
        """Képernyők egymás után (pl. meccs → vizsga → bizonyítvány → befejezés → főképernyő)."""
        if not lepesek:
            return self.fo()
        elso, tobbi = lepesek[0], lepesek[1:]
        elso(lambda: self.lancolat(tobbi))

    # ================= KVIDDICS-TAKTIKÁK =================
    def taktika_adat(self, nev):
        if nev in TAKTIKAK:
            return TAKTIKAK[nev]
        p = self.A["sajat_taktikak"].get(nev)
        if not p:
            return TAKTIKAK["Kiegyensúlyozott"]
        return {"tam": 0.007 * p["T"], "vedp": 0.003 * p["T"], "vedx": 1 - 0.05 * p["V"], "cik_sajat": 1 + 0.07 * p["C"],
                "leiras": f"Saját taktika – támadás {p['T']}, védelem {p['V']}, cikesz {p['C']}"}

    def taktikak_listaja(self):
        return list(self.A["taktikak"]) + list(self.A["sajat_taktikak"])

    def taktika_szakasz(self, p):
        A = self.A
        nincs = A["akcio"] <= 0
        self.szakasz(p, "Taktikakönyvtár", "Taktikákat könyvekből tanulhatsz (Abszol út), vagy kitalálhatsz sajátot! "
                                           "A meccsen minden körben választhatsz közülük.")
        for nev, t in TAKTIKAK.items():
            van = nev in A["taktikak"]
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=12)
            self.cimke(r, ("✔ " if van else "🔒 ".replace("🔒 ", "? ")) + nev, ("URW Bookman", 10, "bold"),
                       TINTA if van else "#a08f6a", width=28, anchor="w").pack(side="left")
            konyv = next((b["nev"] for b in BOLT if nev in b.get("taktika", [])), "")
            self.cimke(r, t["leiras"] if van else f"Könyvből tanulható: {konyv}", ("P052", 9, "italic"),
                       TINTA2 if van else "#a08f6a", wraplength=480, justify="left", anchor="w").pack(side="left")
        self.szakasz(p, "Saját taktika tervezése", "Oszd el a pontokat (összesen legfeljebb 12)! Adj neki nevet. 1 akció. "
                                                   "Legfeljebb 3 saját taktikád lehet.")
        r = tk.Frame(p, bg=PAPIR)
        r.pack(fill="x", padx=12)
        self.cimke(r, "Neve:", FEJ2).pack(side="left")
        self.st_nev = tk.StringVar(value="Saját ")
        tk.Entry(r, textvariable=self.st_nev, font=SZOV, width=24, bg="#f8f0d8").pack(side="left", padx=6)
        self.st_ert = {}
        r2 = tk.Frame(p, bg=PAPIR)
        r2.pack(fill="x", padx=12)
        for kulcs, nev in (("T", "Támadás"), ("V", "Védelem"), ("C", "Cikesz-figyelés")):
            v = tk.IntVar(value=4)
            self.st_ert[kulcs] = v
            tk.Scale(r2, from_=0, to=10, orient="horizontal", label=nev, variable=v, length=170, bg=PAPIR, fg=TINTA,
                     troughcolor=PAPIR2, highlightthickness=0, font=("P052", 10)).pack(side="left", padx=6)
        self.gomb(p, "Megalkotom a taktikát (1 akció)", lambda: self.akcio(self.sajat_taktika), font=FEJ2,
                  state="disabled" if nincs or len(A["sajat_taktikak"]) >= 3 else "normal").pack(anchor="w", padx=14, pady=4)
        for nev, pp in A["sajat_taktikak"].items():
            r = tk.Frame(p, bg=PAPIR)
            r.pack(fill="x", padx=12)
            self.cimke(r, f"✦ {nev}  (T{pp['T']} / V{pp['V']} / C{pp['C']})", KIS).pack(side="left")
            self.gomb(r, "Törlés", lambda n=nev: (A["sajat_taktikak"].pop(n, None), self.ment(), self.fo()),
                      font=("P052", 9)).pack(side="left", padx=6)

    def sajat_taktika(self):
        A = self.A
        nev = self.st_nev.get().strip()[:28] or "Saját taktika"
        p = {k: v.get() for k, v in self.st_ert.items()}
        if sum(p.values()) > 12:
            messagebox.showinfo("Túl sok pont", "Összesen legfeljebb 12 pontot oszthatsz el!")
            A["akcio"] += 1
            return
        if nev in TAKTIKAK:
            nev += " (saját)"
        A["sajat_taktikak"][nev] = p
        self.hat({"kv": 2, "okos": 1})
        self.log(f"Kitaláltál egy új kviddics-taktikát: „{nev}” (támadás {p['T']}, védelem {p['V']}, cikesz {p['C']}).")

    # ================= ISKOLAKÖZI VERSENYEK =================
    def iskolakozi(self, tipus):
        iskola = random.choice(list(ISKOLAK))
        messagebox.showinfo("Iskolaközi verseny", f"Te képviseled a Roxfortot!\nEllenfél: {iskola}\nVersenyszám: "
                                                  f"{ {'parbaj': 'párbaj', 'kviddics': 'kviddics', 'bajital': 'bájitalfőzés', 'kviz': 'tudáskvíz'}[tipus] }")
        if tipus == "parbaj":
            self.parbaj(f"{iskola} bajnoka", lambda gy: self.iskolakozi_vege(gy, iskola, "párbaj"), self.ev() * 4 + 10)
        elif tipus == "kviddics":
            self.kviddics_meccs(lambda: self.iskolakozi_vege(self.km_utolso, iskola, "kviddics"), eles=True, ellen=iskola)
        elif tipus == "bajital":
            cel = random.randint(60, 85)
            self.bajital_jatek(lambda q: self.iskolakozi_vege(q >= cel, iskola, f"bájitalfőzés (ellenfél: {cel}%)"))
        else:
            self.vizsga_kviz(lambda jo: self.iskolakozi_vege(jo >= 4, iskola, "tudáskvíz"), verseny=True)

    def iskolakozi_vege(self, nyert, iskola, nev):
        self.hang("gyozelem" if nyert else "vereseg")
        A = self.A
        if nyert:
            h = {"hirnev": 12, "hp": 40, "vp": 4, "boldog": 6}
            A["szamlalo"]["iskolakozi"] = A["szamlalo"].get("iskolakozi", 0) + 1
            sz = f"✦ GYŐZELEM az iskolaközi versenyen ({nev}) a(z) {iskola} ellen! Az egész Roxfort ünnepel!"
        else:
            h = {"hirnev": 2, "varazs": 1}
            sz = f"Az iskolaközi versenyen ({nev}) most a(z) {iskola} nyert. Szép küzdelem volt!"
        self.hat(h)
        self.log(f"{sz} ({hat_szoveg(h)})")
        messagebox.showinfo("Iskolaközi verseny", sz)
        self.ment()
        self.fo()

    # ================= ÓRA-MINIJÁTÉK (minden 2 hétben) =================
    def ora_jatek(self, vissza):
        self.torol()
        A = self.A
        ev = self.ev()
        t = random.choice(aktiv_targyak(ev, A))
        tanar = {"Átváltoztatástan": "McGalagony", "Bűbájtan": "Flitwick", "Bájitaltan": "Piton" if ev <= 5 else "Lumpsluck",
                 "Sötét varázslatok kivédése": SVK_TANAR.get(ev, "Carrow").split()[-1], "Gyógynövénytan": "Bimba",
                 "Csillagászat": "Sinistra", "Mágiatörténet": "Binns", "Repülés": "Hooch",
                 "Legendás lények gondozása": "Hagrid" if ev >= 3 else "Suettleburn", "Rúnaismeret": "Babbling",
                 "Számmisztika": "Vector", "Jóslástan": "Trelawney", "Mugliismeret": "Burbage"}.get(t, "Dumbledore")
        fej = tk.Frame(self.lap, bg=PAPIR)
        fej.pack(fill="x")
        self.esemeny_kep(fej, {"Bájitaltan": "bájital", "Csillagászat": "csillag", "Repülés": "seprű",
                               "Legendás lények gondozása": "lény", "Sötét varázslatok kivédése": "párbaj"}.get(t, "könyv")
                         ).pack(side="left", padx=6)
        jobb = tk.Frame(fej, bg=PAPIR)
        jobb.pack(side="left", fill="x", expand=True)
        self.cimke(jobb, f"Mai óra: {t}", ("Z003", 30)).pack(anchor="w")
        par = KOZOS_ORA.get(t, {}).get(A["haz"]) or random.choice([h for h in HAZAK if h != A["haz"]])
        self.cimke(jobb, f"Közös óra a {HAZ_TOBBES[par]}" + (" – Piton megint a mardekárosoknak kedvez…" if
                   t == "Bájitaltan" and ev <= 5 and "Mardekár" in (A["haz"], par) else ""),
                   ("P052", 11, "bold"), HAZAK[par]).pack(anchor="w")
        self.cimke(jobb, f"Tanár: {tanar} professzor · Az óra végén kiderül, ki volt a legjobb az osztályban!\n"
                         "1. hely: +2 jegy · 2.: +1 · 3.: +½ · utolsó előtti: -1 · utolsó: -2", KIS_D, TINTA2,
                   justify="left").pack(anchor="w")
        self.ora = {"t": t, "vissza": vissza, "jo": 0, "ossz": 1, "par": par}
        self.ora_keret = tk.Frame(self.lap, bg="#f3e6c4", padx=16, pady=12, highlightthickness=3, highlightbackground=ARANY)
        self.ora_keret.pack(fill="both", expand=True, padx=20, pady=10)
        tipus, jcim, extra = random.choice(ORA_JATEKOK.get(t, [("kerdes", "Kvíz", None)]))
        if tipus == "celzas":
            self.ora_celzas(jcim, extra)
        elif tipus == "celpont":
            self.ora_celpont(jcim, *extra)
        elif tipus == "kockazat":
            self.ora_kockazat(jcim, extra)
        else:
            self.ora_kerdesek = random.sample(ORA_KERDES.get(t, ORA_KERDES["Mágiatörténet"]), 3)
            self.ora["ossz"] = 3
            self.ora_kerdes(0)

    def ora_torol(self):
        for w in self.ora_keret.winfo_children():
            w.destroy()

    def ora_kerdes(self, i):
        self.ora_torol()
        if i >= len(self.ora_kerdesek):
            return self.ora_eredmeny(self.ora["jo"] / self.ora["ossz"])
        q, valaszok = self.ora_kerdesek[i]
        k = self.ora_keret
        self.cimke(k, f"{i + 1}. feladat", FEJ2, TINTA2).pack(anchor="w")
        self.cimke(k, q, ("URW Bookman", 14, "bold"), wraplength=720, justify="left").pack(anchor="w", pady=8)
        opciok = list(valaszok)
        random.shuffle(opciok)
        for o in opciok:
            self.gomb(k, o, lambda o=o: self.ora_valasz(i, o == valaszok[0], valaszok[0]), font=("P052", 12, "bold"),
                      wraplength=680, pady=6).pack(fill="x", pady=3)

    def ora_valasz(self, i, jo, helyes):
        self.hang("jo" if jo else "hiba")
        if jo:
            self.ora["jo"] += 1
        self.ora_torol()
        self.cimke(self.ora_keret, "✔ Helyes!" if jo else f"✖ Nem egészen… A jó válasz: {helyes}",
                   ("URW Bookman", 14, "bold"), ZOLD2 if jo else VOROS, wraplength=700).pack(pady=20)
        self.gomb(self.ora_keret, "Következő  ➜", lambda: self.ora_kerdes(i + 1), font=FEJ2, bg=TINTA, fg=PAPIR).pack()

    def ora_palca(self):
        ev = self.ev()
        hossz = 4 + min(3, ev // 2)
        self.ora["sor"] = [random.choice(PALCA_MOZDULAT) for _ in range(hossz)]
        self.ora["be"] = []
        self.ora["ossz"] = hossz
        k = self.ora_keret
        self.cimke(k, "Flitwick bemutatja a pálcamozdulatot. Jegyezd meg, aztán ismételd meg!", FEJ2).pack(pady=6)
        self.cimke(k, "  ".join(self.ora["sor"]), ("DejaVu Sans", 34, "bold"), VOROS).pack(pady=10)
        self.gomb(k, "Megjegyeztem!", self.ora_palca_be, font=FEJ2, bg=TINTA, fg=PAPIR).pack()

    def ora_palca_be(self):
        self.ora_torol()
        k = self.ora_keret
        self.cimke(k, "Ismételd meg a mozdulatsort!", FEJ2).pack(pady=6)
        self.ora_kijelzo = self.cimke(k, "", ("DejaVu Sans", 30, "bold"), TINTA)
        self.ora_kijelzo.pack(pady=8)
        g = tk.Frame(k, bg="#f3e6c4")
        g.pack()
        for m in PALCA_MOZDULAT:
            self.gomb(g, m, lambda m=m: self.ora_palca_lep(m), font=("DejaVu Sans", 20, "bold"), width=3).pack(side="left", padx=4)

    def ora_palca_lep(self, m):
        o = self.ora
        o["be"].append(m)
        self.ora_kijelzo.configure(text="  ".join(o["be"]))
        if len(o["be"]) >= len(o["sor"]):
            jo = sum(1 for a, b in zip(o["be"], o["sor"]) if a == b)
            self.ora["jo"] = jo
            self.root.after(600, lambda: self.ora_eredmeny(jo / len(o["sor"])))

    def ora_sorrend(self, cim, sor, zavaro, mutat=True):
        o = self.ora
        o["sor"], o["i"], o["hiba"], o["ossz"] = list(sor), 0, 0, len(sor)
        k = self.ora_keret
        self.cimke(k, cim, FEJ2, wraplength=720).pack(pady=6)
        if mutat or True:
            self.cimke(k, "  →  ".join(sor), ("URW Bookman", 13, "bold"), VOROS, wraplength=720).pack(pady=8)
        self.gomb(k, "Megjegyeztem!", lambda: self.ora_sorrend_be(zavaro), font=FEJ2, bg=TINTA, fg=PAPIR).pack()

    def ora_sorrend_be(self, zavaro):
        o = self.ora
        self.ora_torol()
        k = self.ora_keret
        self.cimke(k, "Most te jössz: jó sorrendben kattints! (3 hiba után vége)", FEJ2).pack(pady=6)
        self.ora_kijelzo = self.cimke(k, "", ("P052", 12, "bold"), ZOLD2, wraplength=720)
        self.ora_kijelzo.pack(pady=4)
        g = tk.Frame(k, bg="#f3e6c4")
        g.pack(fill="x")
        elemek = o["sor"] + zavaro
        random.shuffle(elemek)
        for i, e in enumerate(elemek):
            self.gomb(g, e, lambda e=e: self.ora_sorrend_lep(e), font=("P052", 11, "bold")).grid(
                row=i // 3, column=i % 3, sticky="we", padx=3, pady=3)
            g.columnconfigure(i % 3, weight=1)

    def ora_sorrend_lep(self, e):
        o = self.ora
        if o.get("kesz"):
            return
        if e == o["sor"][o["i"]]:
            o["i"] += 1
            self.ora_kijelzo.configure(text="✔ " + "  →  ".join(o["sor"][:o["i"]]), fg=ZOLD2)
        else:
            o["hiba"] += 1
            self.ora_kijelzo.configure(text=f"✖ Rossz! ({e})  Hibák: {o['hiba']}/3", fg=VOROS)
        if o["i"] >= len(o["sor"]) or o["hiba"] >= 3:
            o["kesz"] = True
            pont = max(0.0, (o["i"] - o["hiba"] * 0.5) / len(o["sor"]))
            self.root.after(600, lambda: self.ora_eredmeny(pont))

    def ora_eredmeny(self, arany):
        if not self.ora_keret.winfo_exists():
            return
        A = self.A
        o = self.ora
        t = o["t"]
        ev = self.ev()
        sajat = max(0, min(100, round(arany * 85 + (A["s"][ORA_STAT[t]] - 40) / 4 + random.uniform(-3, 3))))
        par = o.get("par") or random.choice([h for h in HAZAK if h != A["haz"]])
        tarsak = [n for n, (h, e) in DIAKOK.items() if e <= ev and h in (A["haz"], par)
                  and n not in IDOSEBB and n not in FIATALABB]
        if len(tarsak) < 7:
            tarsak += [n for n, (h, e) in DIAKOK.items() if e <= ev and n not in tarsak and n not in IDOSEBB
                       and n not in FIATALABB]
        tarsak = random.sample(tarsak, min(7, len(tarsak)))
        piton = t == "Bájitaltan" and ev <= 5
        if piton:                                            # Piton részrehajlása
            sajat = max(0, min(100, sajat + (6 if A["haz"] == "Mardekár" else -6 if A["haz"] == "Griffendél" else 0)))
        eredm = []
        for n in tarsak:
            p = random.gauss(58, 15)
            p += {"Hermione Granger": 30, "Neville Longbottom": -8, "Crak": -22, "Monstro": -22, "Draco Malfoy": 6,
                  "Padma Patil": 10, "Terry Boot": 8, ELLENSEG: 12}.get(n, 0)
            if n == "Neville Longbottom":
                p += {"Bájitaltan": -20, "Gyógynövénytan": 35}.get(t, 0)
            if n in ("Harry Potter", "Ginny Weasley") and t == "Repülés":
                p += 30
            if piton:
                p += {"Mardekár": 8, "Griffendél": -6}.get(DIAKOK.get(n, ("", 1))[0], 0)
            eredm.append((n, max(3, min(100, round(p)))))
        eredm.append((A["nev"] + " (te)", sajat))
        eredm.sort(key=lambda x: -x[1])
        hely = [n for n, _ in eredm].index(A["nev"] + " (te)") + 1
        db = len(eredm)
        jegy_d = {1: 2, 2: 1, 3: 0.5}.get(hely, 0)
        if hely == db:
            jegy_d = -2
        elif hely == db - 1:
            jegy_d = -1
        pont_d = round(jegy_d * 12)
        elotte = jegy(A["jegy"].get(t, 50))[0]
        h = {"j:" + t: pont_d} if pont_d else {}
        if hely <= 3:
            self.szamol("ora_top3")
        if hely == 1:
            h["hp"] = 10
            A["szamlalo"]["ora_elso"] = A["szamlalo"].get("ora_elso", 0) + 1
        self.hat(h)
        utana = jegy(A["jegy"].get(t, 50))[0]
        self.elismeres_ellenoriz()
        self.log(f"Óra – {t}: {sajat} pont, {hely}. hely az osztályban ({db} diák). Jegy: {elotte} → {utana}.")
        self.ment()
        self.ora_torol()
        k = self.ora_keret
        self.hang("gyozelem" if hely <= 3 else "vereseg" if hely >= db - 1 else "esemeny")
        self.cimke(k, f"Az eredményed: {sajat} pont – {hely}. hely!", ("URW Bookman", 18, "bold"),
                   ZOLD2 if hely <= 3 else VOROS if hely >= db - 1 else TINTA).pack()
        valt = {2: "+2 jegy!", 1: "+1 jegy!", 0.5: "+½ jegy!", 0: "a jegyed nem változott", -1: "-1 jegy…", -2: "-2 jegy…"}[jegy_d]
        self.cimke(k, f"{t}: {elotte} → {utana}  ({valt})", ("URW Bookman", 13, "bold"), JEGY_SZIN[utana]).pack(pady=4)
        tabla = tk.Frame(k, bg="#f3e6c4")
        tabla.pack(pady=4)
        for i, (n, p) in enumerate(eredm):
            en = n.endswith("(te)")
            szin = ARANY if en else ("#f3e6c4" if i % 2 else "#ead9b0")
            tk.Label(tabla, text=f"{i + 1}.", font=("P052", 11, "bold"), bg=szin, width=4).grid(row=i, column=0, sticky="we")
            tk.Label(tabla, text=n, font=("P052", 11, "bold" if en else "normal"), bg=szin, width=26, anchor="w").grid(
                row=i, column=1, sticky="we")
            c = tk.Canvas(tabla, width=180, height=12, bg=szin, highlightthickness=0)
            c.create_rectangle(0, 2, 1.8 * p, 11, fill=ZOLD2 if en else TINTA2, width=0)
            c.grid(row=i, column=2, padx=4)
            tk.Label(tabla, text=str(p), font=("P052", 11), bg=szin, width=4).grid(row=i, column=3)
        self.gomb(k, "Tovább  ➜", o["vissza"], bg=VOROS, fg="#f3e2b5", font=FEJ2, padx=20).pack(pady=6)

    # ================= NAPI KIHÍVÁS =================
    def szamol(self, kulcs, d=1):
        self.A["szamlalo"][kulcs] = self.A["szamlalo"].get(kulcs, 0) + d

    def uj_kihivas(self):
        A = self.A
        lehet = [k for k in KIHIVASOK if not (k[0] == "edzes1" and not A["kviddics"]["szerep"])]
        kid, sz, kulcs, cel = random.choice(lehet)
        alap = A["hazpont"].get(A["haz"], 0) if kulcs == "hp" else A["szamlalo"].get(kulcs, 0)
        A["kihivas"] = {"id": kid, "sz": sz, "kulcs": kulcs, "cel": cel, "alap": alap, "kesz": False}

    def kihivas_allas(self):
        A = self.A
        k = A.get("kihivas")
        if not k:
            return 0, 1
        most = A["hazpont"].get(A["haz"], 0) if k["kulcs"] == "hp" else A["szamlalo"].get(k["kulcs"], 0)
        return max(0, most - k["alap"]), k["cel"]

    def kihivas_ellenoriz(self):
        A = self.A
        k = A.get("kihivas")
        if not k or k["kesz"]:
            return
        van, cel = self.kihivas_allas()
        if van >= cel:
            k["kesz"] = True
            h = {"vp": 2, "boldog": 3, "hp": 10}
            self.hat(h)
            self.szamol("kihivas")
            self.log(f"✦ NAPI KIHÍVÁS TELJESÍTVE: {k['sz']} ({hat_szoveg(h)})")
            self.ment()
            self.hang("erem")
            messagebox.showinfo("Kihívás teljesítve!", f"✦ {k['sz']}\n\nJutalom: {hat_szoveg(h)}")

    # ================= HÁZIÁLLATOK =================
    def allat_szint(self, tid):
        return allat_szint_xp(self.A["allat_xp"].get(tid, 0))

    def allat_nev(self, tid):
        return self.A["allatnev"].get(tid, BOLT_ID[tid]["nev"])

    def allat_nevadas(self, tid):
        nev = simpledialog.askstring("Háziállat neve", f"Hogy hívják az új háziállatodat? ({BOLT_ID[tid]['nev']})",
                                     parent=self.root)
        nev = (nev or "").strip()[:20] or random.choice(ALLAT_NEVEK.get(tid, ["Pamacs"]))
        self.A["allatnev"][tid] = nev
        self.A["allat_xp"].setdefault(tid, 0)
        return nev

    def allat_jatek(self, tid):
        self.hang("allat")
        A = self.A
        elotte = self.allat_szint(tid)
        A["allat_xp"][tid] = A["allat_xp"].get(tid, 0) + 4
        h = {"boldog": 3 + elotte // 2}
        self.hat(h)
        sz = f"Játszottál vele: {self.allat_nev(tid)}. ({hat_szoveg(h)})"
        if self.allat_szint(tid) > elotte:
            sz += f" ✦ {self.allat_nev(tid)} szintet lépett: {self.allat_szint(tid)}. szint!"
        self.log(sz)

    # ================= BOSS-HARC (évente) =================
    def szorny_rajz(self, c, x, y, szin, tag):
        c.create_oval(x - 70, y - 50, x + 60, y + 75, fill=szin, outline="#111", width=2, tags=tag)
        c.create_oval(x - 45, y - 95, x + 25, y - 30, fill=szin, outline="#111", width=2, tags=tag)
        for ex in (-30, -5):
            c.create_oval(x + ex, y - 75, x + ex + 12, y - 63, fill="#ff3020", outline="", tags=tag)
        c.create_line(x - 60, y - 10, x - 100, y + 20, fill=szin, width=12, tags=tag)
        c.create_line(x + 50, y - 10, x + 80, y + 30, fill=szin, width=12, tags=tag)
        c.create_line(x - 35, y - 45, x - 5, y - 40, fill="#ffffff", width=3, tags=tag)
        return x - 100, y + 20

    def boss_harc(self, vissza):
        self.hang("boss")
        ev = self.ev()
        nev, szin, hp, lepesek, leiras = BOSSOK.get(ev, BOSSOK[7])
        if not messagebox.askyesno("FŐELLENSÉG!", f"✦ {nev} ✦\n\n{leiras}\n\nSzembeszállsz vele?"):
            self.hat({"hirnev": -3})
            self.log(f"{nev} támadt a kastélyra – te elbújtál. Mások győzték le. (-3 Hírnév)")
            self.ment()
            return vissza()

        def vege(gyoz):
            if gyoz:
                h = {"hirnev": 12, "varazs": 4, "vp": 4, "hp": 40}
                self.szamol("boss")
                sz = f"✦ LEGYŐZTED: {nev}! Az egész kastély ünnepel téged!"
            else:
                h = {"egeszseg": -10, "boldog": -4, "varazs": 2}
                sz = f"{nev} túl erős volt… a tanárok mentettek meg."
            self.hat(h)
            self.log(f"{sz} ({hat_szoveg(h)})")
            self.ment()
            vissza()
        self.parbaj(nev, vege, 0, boss={"hp": hp, "lepesek": lepesek, "szin": szin})

    # ================= RAJTAÜTÉS A FOLYOSÓN =================
    def rajtautes(self, nevek):
        self.hang("talalat")
        A = self.A
        ev = self.ev()
        lista = nevek.split("|")

        def vege(gyoz):
            if gyoz:
                h = {"hirnev": 8, "varazs": 3, "hp": 15}
                for n in lista:
                    h["@" + n] = -5
                sz = "Mindhármukat legyőzted! Elfutottak, mint a nyulak."
            else:
                h = {"egeszseg": -8, "boldog": -4, "g": -2}
                sz = "Túl sokan voltak… elvették a zsebpénzedet."
            self.hat(h)
            self.log(f"⚔ Rajtaütés a folyosón: {sz} ({hat_szoveg(h)})")
            self.ment()
            self.fo()
        self.parbaj(" + ".join(n.split()[0] for n in lista), vege, 0,
                    boss={"hp": 70 + ev * 15, "lepesek": RAJTA_LEPESEK, "szin": "#3a3a4a", "csoport": True})

    # ================= ÓRA-JÁTÉKOK: célzás, célpont, kockázat =================
    def ora_celzas(self, cim, ikon):
        o = self.ora
        o.update(proba=0, pont=0.0, ossz=3, var=False)
        k = self.ora_keret
        self.cimke(k, cim, FEJ2, wraplength=720).pack(pady=4)
        self.cimke(k, "Nyomd meg a MOST! gombot (vagy a szóközt), amikor a jel a zöld sávban van. 3 próbálkozás.",
                   KIS_D, TINTA2).pack()
        c = tk.Canvas(k, width=640, height=110, bg="#2a2040", highlightthickness=2, highlightbackground=ARANY)
        c.pack(pady=8)
        self.cl = {"c": c, "x": 20.0, "dir": 1, "ikon": ikon}
        self.cl_info = self.cimke(k, "", ("URW Bookman", 13, "bold"), TINTA)
        self.cl_info.pack()
        self.cl_gomb = self.gomb(k, "MOST!  ✦", self.cl_most, bg=VOROS, fg="#f3e2b5", font=("URW Bookman", 16, "bold"), padx=30)
        self.cl_gomb.pack(pady=6)
        self.root.bind("<space>", lambda e: self.cl_most())
        self.cl_uj()

    def cl_uj(self):
        cl, o = self.cl, self.ora
        szel = [120, 90, 66][o["proba"]]
        cl["z0"] = random.uniform(60, 640 - 60 - szel)
        cl["z1"] = cl["z0"] + szel
        cl["seb"] = 5 + o["proba"] * 1.2
        o["var"] = True
        self.cl_gomb.configure(state="normal")
        self.cl_tick()

    def cl_tick(self):
        cl, o = self.cl, self.ora
        c = cl["c"]
        if not c.winfo_exists():
            return
        if o["var"]:
            cl["x"] += cl["seb"] * cl["dir"]
            if cl["x"] > 620 or cl["x"] < 20:
                cl["dir"] *= -1
        c.delete("all")
        c.create_rectangle(20, 45, 620, 70, fill="#4a3a60", outline="")
        c.create_rectangle(cl["z0"], 40, cl["z1"], 75, fill="#3fae4f", outline="#9fffaa", width=2)
        c.create_text(cl["x"], 25, text=cl["ikon"], font=("DejaVu Sans", 18, "bold"), fill="#ffd36b")
        c.create_line(cl["x"], 38, cl["x"], 80, fill="#ffd36b", width=4)
        c.create_text(320, 95, text=f"Próbálkozás: {min(3, o['proba'] + 1)}/3   ·   Pont: {o['pont']:.1f}",
                      font=("P052", 10, "bold"), fill="#f3e2b5")
        if o["var"]:
            self.anim_id = self.root.after(30, self.cl_tick)

    def cl_most(self):
        cl, o = self.cl, self.ora
        if not o.get("var"):
            return
        o["var"] = False
        self.cl_gomb.configure(state="disabled")
        x, z0, z1 = cl["x"], cl["z0"], cl["z1"]
        kozep = (z0 + z1) / 2
        if z0 <= x <= z1:
            p = 1.0 if abs(x - kozep) < (z1 - z0) / 4 else 0.8
            sz = "TÖKÉLETES!" if p == 1 else "Szép!"
        elif z0 - 30 <= x <= z1 + 30:
            p, sz = 0.4, "Majdnem…"
        else:
            p, sz = 0.0, "Mellé!"
        o["pont"] += p
        self.hang("jo" if p >= 0.8 else "varazslat" if p > 0 else "hiba")
        o["proba"] += 1
        self.cl_info.configure(text=sz, fg=ZOLD2 if p >= 0.8 else (ARANY if p > 0 else VOROS))
        self.cl_tick()
        if o["proba"] >= 3:
            self.root.unbind("<space>")
            self.anim_id = self.root.after(900, lambda: self.ora_eredmeny(o["pont"] / 3))
        else:
            self.anim_id = self.root.after(900, self.cl_uj)

    def ora_celpont(self, cim, nev, szin):
        o = self.ora
        o.update(db=0, talalt=0, ossz=10)
        k = self.ora_keret
        self.cimke(k, cim, FEJ2, wraplength=720).pack(pady=4)
        self.cimke(k, f"Kattints a felbukkanó {nev}, mielőtt eltűnnek! 10 darab jön.", KIS_D, TINTA2).pack()
        c = tk.Canvas(k, width=640, height=260, bg="#1e2a1e" if szin == "zold" else "#1a1430", highlightthickness=2,
                      highlightbackground=ARANY, cursor="crosshair")
        c.pack(pady=6)
        for _ in range(40):
            x, y = random.uniform(0, 640), random.uniform(0, 260)
            c.create_oval(x, y, x + 2, y + 2, fill="#4a4a6a", outline="")
        self.cp = {"c": c, "nev": nev, "szin": {"zold": "#7fdc6f", "arany": "#ffd36b", "lila": "#c77dff",
                                                "piros": "#ff6a4a"}.get(szin, "#ffd36b")}
        self.cp_info = self.cimke(k, "Figyelj…", ("URW Bookman", 13, "bold"), TINTA)
        self.cp_info.pack()
        self.anim_id = self.root.after(900, self.cp_kovetkezo)

    def cp_kovetkezo(self):
        o, cp = self.ora, self.cp
        c = cp["c"]
        if not c.winfo_exists():
            return
        c.delete("cel")
        if o["db"] >= 10:
            return self.anim_id_set(self.root.after(600, lambda: self.ora_eredmeny(o["talalt"] / 10)))
        o["db"] += 1
        x, y = random.uniform(40, 600), random.uniform(40, 220)
        r = 26
        c.create_oval(x - r - 8, y - r - 8, x + r + 8, y + r + 8, fill="", outline=cp["szin"], width=1, tags="cel")
        c.create_oval(x - r, y - r, x + r, y + r, fill=cp["szin"], outline="white", width=2, tags="cel")
        c.create_text(x, y, text="✦", font=("P052", 16, "bold"), fill="#222", tags="cel")
        c.tag_bind("cel", "<Button-1>", lambda e: self.cp_talalat())
        o["aktiv"] = True
        ido = max(1100, 1600 - self.ev() * 50)
        self.anim_id = self.root.after(ido, self.cp_elmult)

    def anim_id_set(self, i):
        self.anim_id = i

    def cp_elmult(self):
        o = self.ora
        if o.get("aktiv"):
            o["aktiv"] = False
            self.cp_info.configure(text=f"Elszökött!   Találat: {o['talalt']}/{o['db']}", fg=VOROS)
            self.cp_kovetkezo()

    def cp_talalat(self):
        o = self.ora
        if not o.get("aktiv"):
            return
        self.hang("talalat")
        o["aktiv"] = False
        o["talalt"] += 1
        if self.anim_id:
            self.root.after_cancel(self.anim_id)
        self.cp_info.configure(text=f"TALÁLT!   Találat: {o['talalt']}/{o['db']}", fg=ZOLD2)
        self.cp["c"].delete("cel")
        self.anim_id = self.root.after(350, self.cp_kovetkezo)

    def ora_kockazat(self, cim, lepesek):
        o = self.ora
        o.update(lepes=0, pont=0, ossz=len(lepesek), lepesek=lepesek, kesz=False)
        k = self.ora_keret
        self.cimke(k, cim, FEJ2, wraplength=720).pack(pady=4)
        self.cimke(k, "Minden lépés pontot ér, de egyre kockázatosabb! Ha elrontod, a pontjaid fele elvész. "
                      "Bármikor megállhatsz és beadhatod.", KIS_D, TINTA2, wraplength=720).pack()
        self.kz_c = tk.Canvas(k, width=640, height=120, bg="#f8f0d8", highlightthickness=2, highlightbackground=ARANY)
        self.kz_c.pack(pady=6)
        self.kz_info = self.cimke(k, "", ("URW Bookman", 13, "bold"), TINTA, wraplength=700)
        self.kz_info.pack()
        g = tk.Frame(k, bg="#f3e6c4")
        g.pack(pady=4)
        self.kz_tovabb = self.gomb(g, "", self.kz_lep, bg=VOROS, fg="#f3e2b5", font=FEJ2, padx=14)
        self.kz_tovabb.pack(side="left", padx=6)
        self.kz_bead = self.gomb(g, "Megállok, beadom ✔", self.kz_vege, bg=TINTA, fg=PAPIR, font=FEJ2, padx=14)
        self.kz_bead.pack(side="left", padx=6)
        self.kz_rajz()

    def kz_esely(self):
        return [95, 85, 75, 65, 55, 45, 40][min(6, self.ora["lepes"])]

    def kz_rajz(self, hiba=False):
        o = self.ora
        c = self.kz_c
        c.delete("all")
        n = o["ossz"]
        for i, nev in enumerate(o["lepesek"]):
            x0 = 20 + i * (600 / n)
            kesz = i < o["lepes"]
            c.create_rectangle(x0 + 3, 20, x0 + 600 / n - 3, 70,
                               fill=(VOROS if hiba and i == o["lepes"] else ZOLD if kesz else "#e3d3a8"), outline=TINTA2)
            c.create_text(x0 + 300 / n, 45, text=nev, font=("P052", 9, "bold"), width=600 / n - 8,
                          fill="white" if kesz else TINTA)
        c.create_text(320, 95, text=f"Pont: {o['pont']} / {n}", font=("URW Bookman", 13, "bold"), fill=TINTA)
        if not o["kesz"] and o["lepes"] < n:
            self.kz_tovabb.configure(text=f"Merem! Következő: {o['lepesek'][o['lepes']]} ({self.kz_esely()}% esély)")

    def kz_lep(self):
        o = self.ora
        if o["kesz"]:
            return
        if random.random() * 100 < self.kz_esely():
            self.hang("varazslat")
            o["lepes"] += 1
            o["pont"] += 1
            self.kz_info.configure(text=random.choice(["Sikerült!", "Szuper!", "Ez az!", "Tökéletes!"]), fg=ZOLD2)
            self.kz_rajz()
            if o["lepes"] >= o["ossz"]:
                self.kz_info.configure(text="MINDET MEGCSINÁLTAD! Fantasztikus!", fg=ZOLD2)
                self.kz_vege()
        else:
            o["pont"] = o["pont"] // 2
            self.hang("robbanas")
            self.kz_rajz(hiba=True)
            self.kz_info.configure(text="HOPPÁ! Elrontottad… a pontjaid fele elveszett.", fg=VOROS)
            self.kz_vege()

    def kz_vege(self):
        o = self.ora
        if o["kesz"]:
            return
        o["kesz"] = True
        self.kz_tovabb.configure(state="disabled")
        self.kz_bead.configure(state="disabled")
        self.kz_rajz()
        self.anim_id = self.root.after(1100, lambda: self.ora_eredmeny(o["pont"] / o["ossz"]))

    # ================= TANTÁRGYVÁLASZTÁS =================
    def targyvalasztas(self, vissza):
        self.torol()
        A = self.A
        self.cimke(self.lap, "Tantárgyválasztás", CIM).pack()
        self.cimke(self.lap, "A 3. évtől új tantárgyakat vehetsz fel. Válassz legalább 2-t, legfeljebb 3-at!",
                   SZOV_D, TINTA2).pack(pady=4)
        self.tv = {}
        keret = tk.Frame(self.lap, bg=PAPIR)
        keret.pack(fill="x", padx=30, pady=8)
        for t, (tanar, leiras) in VALASZTHATO.items():
            v = tk.IntVar(value=0)
            self.tv[t] = v
            r = tk.Frame(keret, bg=PAPIR2, padx=10, pady=6, highlightthickness=1, highlightbackground=TINTA2)
            r.pack(fill="x", pady=3)
            tk.Checkbutton(r, text=t, variable=v, font=FEJ2, bg=PAPIR2, fg=TINTA, activebackground=PAPIR2,
                           selectcolor=PAPIR, command=self.tv_frissit).pack(anchor="w")
            self.cimke(r, f"{tanar} · {leiras}", KIS_D, TINTA2, wraplength=700, justify="left").pack(anchor="w", padx=26)
        self.tv_cimke = self.cimke(self.lap, "Kiválasztva: 0", FEJ2, VOROS)
        self.tv_cimke.pack()
        self.gomb(self.lap, "Beiratkozom  ✒", lambda: self.tv_kesz(vissza), bg=VOROS, fg="#f3e2b5", font=FEJ, padx=20).pack(pady=8)

    def tv_frissit(self):
        db = sum(v.get() for v in self.tv.values())
        self.tv_cimke.configure(text=f"Kiválasztva: {db}" + ("  ✔" if 2 <= db <= 3 else "  (2 vagy 3 kell)"),
                                fg=ZOLD2 if 2 <= db <= 3 else VOROS)

    def tv_kesz(self, vissza):
        A = self.A
        valasztott = [t for t, v in self.tv.items() if v.get()]
        if not 2 <= len(valasztott) <= 3:
            messagebox.showinfo("Tantárgyválasztás", "Legalább 2, legfeljebb 3 tantárgyat válassz!")
            return
        A["valaszthato"] = valasztott
        for t in valasztott:
            A["jegy"].setdefault(t, 52 + A["s"]["okos"] // 6)
            A["jegy_eleje"].setdefault(t, A["jegy"][t])
        self.log(f"✦ Felvett tantárgyaid a 3. évtől: {', '.join(valasztott)}.")
        self.ment()
        vissza()

    def ravasz_valasztas(self, vissza):
        self.torol()
        A = self.A
        targyak = aktiv_targyak(5, A)
        if not A.get("rbf"):
            A["rbf"] = {t: jegy(A["jegy"].get(t, 50))[0] for t in targyak}
        rbf = A["rbf"]

        def mehet(t):
            return JEGY_ERTEK[rbf.get(t, "T")] >= (4 if t == "Bájitaltan" else 5)
        jo = [t for t in targyak if mehet(t)]
        if len(jo) < 3:                                 # pótfelvétel a legjobb jegyekből
            for t in sorted(targyak, key=lambda x: -A["jegy"].get(x, 0)):
                if t not in jo and len(jo) < 3:
                    jo.append(t)
        self.cimke(self.lap, "RAVASZ-tantárgyak", CIM).pack()
        self.cimke(self.lap, "Az RBF-jegyeid alapján választhatsz. Legalább V (Bájitaltanból E) kell. "
                             "Válassz 3–6 tantárgyat a 6. és 7. évre!", SZOV_D, TINTA2, wraplength=760).pack(pady=4)
        self.rv = {}
        keret = tk.Frame(self.lap, bg=PAPIR)
        keret.pack(fill="x", padx=30, pady=6)
        for t in targyak:
            b = rbf.get(t, "T")
            v = tk.IntVar(value=0)
            self.rv[t] = v
            r = tk.Frame(keret, bg=PAPIR2 if t in jo else "#d8c79c", padx=10, pady=4)
            r.pack(fill="x", pady=2)
            tk.Checkbutton(r, text=t, variable=v, font=FEJ2, bg=r["bg"], fg=TINTA, activebackground=r["bg"],
                           selectcolor=PAPIR, state="normal" if t in jo else "disabled").pack(side="left")
            self.cimke(r, f"RBF: {b}", ("URW Bookman", 14, "bold"), JEGY_SZIN[b]).pack(side="right")
            if t not in jo:
                self.cimke(r, "nem elég jó jegy", KIS_D, VOROS).pack(side="right", padx=10)
        self.gomb(self.lap, "Kiválasztom  ✒", lambda: self.rv_kesz(vissza), bg=VOROS, fg="#f3e2b5", font=FEJ, padx=20).pack(pady=8)

    def rv_kesz(self, vissza):
        A = self.A
        valasztott = [t for t, v in self.rv.items() if v.get()]
        if not 3 <= len(valasztott) <= 6:
            messagebox.showinfo("RAVASZ", "3–6 tantárgyat válassz!")
            return
        A["ravasz"] = valasztott
        self.log(f"✦ RAVASZ-tantárgyaid: {', '.join(valasztott)}.")
        self.ment()
        vissza()

    # --- KÖR VÉGE ---
    def kovetkezo(self):
        self.hang("kor")
        A = self.A
        A["elozo"] = dict(A["s"])            # ehhez képest mutatjuk a ▲/▼ változást
        ido_most = self.ido()
        msg = []
        # lassú, körönkénti változások
        h = {"vp": 1}
        if A["haz"] == "Mardekár":
            h["vp"] += 1
        if ido_most == "tan":
            h["boldog"] = -1                  # honvágy, tanulás, fáradtság
            h["okos" if A["kor"] % 2 == 0 else "varazs"] = 1   # tanórák
        else:
            h["boldog"] = 2
            h["egeszseg"] = 2
        if A["haz"] == "Hugrabug":
            h["boldog"] = h.get("boldog", 0) + 1
        if A["s"]["egeszseg"] < 60:
            h["egeszseg"] = h.get("egeszseg", 0) + 1
        if A.get("idojaras") == "napos":
            h["boldog"] = h.get("boldog", 0) + 1
        elif A.get("idojaras") == "viharos":
            h["boldog"] = h.get("boldog", 0) - 1
        if ido_most == "tan":                # házpontok a többi háznak is
            for hz in A["hazpont"]:
                A["hazpont"][hz] += random.randint(0, 22) if hz != A["haz"] else random.randint(0, 8)
        for tid in A["szoba"]:                # háziállatok
            if tid in ALLATOK:
                elotte = self.allat_szint(tid)
                A["allat_xp"][tid] = A["allat_xp"].get(tid, 0) + 1
                if self.allat_szint(tid) > elotte:
                    msg.append(f"♥ {self.allat_nev(tid)} szintet lépett: {self.allat_szint(tid)}. szint!")
                if self.allat_szint(tid) >= 3:
                    h["boldog"] = h.get("boldog", 0) + (self.allat_szint(tid) - 1) // 2
            for kk, v in BOLT_ID[tid].get("kor", {}).items():
                if kk == "kapcs":             # bagoly/főnix: levél egy barátnak
                    jo = [n for n, pt in A["diak"].items() if pt > -20]
                    if jo:
                        n = random.choice(jo)
                        h["@" + n] = h.get("@" + n, 0) + v
                elif v:
                    h[kk] = h.get(kk, 0) + v
        if any(v >= 60 for v in A["diak"].values()):   # legjobb barát
            h["boldog"] = h.get("boldog", 0) + 1
        self.hat(h)
        if A["s"]["boldog"] <= 15:
            self.hat({"okos": -1})
            msg.append("Nagyon szomorú vagy, nehezen tudsz figyelni órán (-1 Okosság).")

        k_most = datum(A["kor"])[2]
        if ido_most == "tan":
            self.jegyek_valtozas()
        # fókuszok (ház fája + közös fa)
        for fa, F in ((self.fa(), A["fokusz"]), (KOZOS_FA, A["fokusz2"])):
            if F["fut"]:
                F["hatra"] -= 1
                if F["hatra"] <= 0:
                    f = next(x for x in fa if x["id"] == F["fut"])
                    self.hat(f["hatas"])
                    F["kesz"].append(f["id"])
                    F["fut"] = None
                    msg.append(f"✔ Fókusz kész: {f['nev']} ({hat_szoveg(f['hatas'])}).")
                    self.root.after(500, lambda: self.hang("fokusz_kesz"))

        # gyengélkedő
        A["akcio"] = AKCIO_KOR + A["akcio_plusz"]
        A["kor"] += 1
        ev, _, k = datum(A["kor"])
        if A["s"]["egeszseg"] <= 15:
            self.hat({"egeszseg": 20})
            A["akcio"] = 0
            msg.append("Összeestél! Madam Pomfrey a gyengélkedőre vitt. Ebben a körben pihenned kell (0 akció, +20 Egészség).")

        for m in msg:
            self.log(m)
        uj = idoszak(k)
        if uj != "tan" and uj != ido_most:
            self.log({"oszi": "Kezdődik az őszi szünet. A legtöbben hazautaznak – te a kastélyban maradsz.",
                      "teli": "Kezdődik a téli szünet. Karácsony a Roxfortban – csak a bentmaradók vannak itt.",
                      "tavaszi": "Kezdődik a tavaszi szünet. A kastély csendes.",
                      "nyar": "☀ Vége a tanévnek. A többiek hazautaznak… te maradsz. A kastély csendes lesz."}[uj])
        if k == 0:
            self.uj_ev(ev)
        self.ful = "naplo"
        self.ment()
        honap = (datetime.date(1990 + ev, 9, 1) + datetime.timedelta(days=14 * k)).month
        A["idojaras"] = idojaras_sorsol(honap)
        self.uj_kihivas()
        lepesek = []
        if idoszak(k) == "tan" and k == BOSS_KOR:
            lepesek.append(self.boss_harc)
        kv = A["kviddics"]
        if ido_most == "tan" and k_most in MECCS_KOROK and kv["szerep"]:
            if kv["szerep"] in POSZTOK:
                messagebox.showinfo("Kviddicsmeccs!", f"Ma bajnoki kviddicsmeccs van! Idő: {IDOJARAS[A['idojaras']]}. Irány a pálya!")
                lepesek.append(lambda nx: self.kviddics_meccs(nx, eles=True))
            elif random.random() < 0.4:
                messagebox.showinfo("Kviddicsmeccs!", "Ma meccs van – és az edző beállít téged csereként (Hajtó)!")
                lepesek.append(lambda nx: self.kviddics_meccs(nx, eles=True, poz="Hajtó"))
            else:
                self.hat({"boldog": 1, "kv": 1})
                self.log("Kviddicsmeccs volt: a cserepadról szurkoltál a csapatnak.")
        if idoszak(k) == "tan" and k != 19:
            lepesek.insert(0, self.ora_jatek)
        if k == 19:
            lepesek.append(self.vizsga_kviz)
        if k == 20:
            lepesek.append(self.evvegi_konyv)
            if ev == 2:
                lepesek.append(self.targyvalasztas)
            if ev == 5:
                lepesek.append(self.ravasz_valasztas)
            if ev == 7 and not A.get("befejezes"):
                lepesek.append(self.befejezes)
        self.lancolat(lepesek)

    def uj_ev(self, ev):
        A = self.A
        A["volt"] = []
        for t in aktiv_targyak(ev, A):
            A["jegy"].setdefault(t, 52 + A["s"]["okos"] // 6)
        A["jegy_eleje"] = dict(A["jegy"])
        A["hazpont"] = {h: 0 for h in HAZAK}
        self.rang_ellenoriz(ev)
        if ev >= 4 and not A.get("roxmorts"):
            A["lanc"] = "engedely"
        if ev in REJTELYEK:
            self.log(f"Új rejtély vár rád ebben az évben: „{REJTELYEK[ev]['cim']}”. Figyeld a nyomokat!")
        self.log(f"✦ Új év, új lehetőségek: a fókuszfád kibővült, és új varázslatokat tanulhatsz ({ev}. évfolyam)!")
        self.log(f"Kezdődik a(z) {ev}. évfolyam ({1990 + ev}/{1991 + ev}). "
                 "Megérkeznek a diákok.")
        for t in aktiv_tanarok(ev):
            if t not in A["tanar"]:
                A["tanar"][t] = 40 if t == HAZVEZETO[A["haz"]] else 10
                self.log(f"Új tanár: {t} ({targy(t, ev)}).")
        # kötelező tanszerek
        pz = A["penz"]
        if A["osztondij"] and ev <= OSZTONDIJ_EV:
            self.log(f"A Roxforti Ösztöndíjprogram kifizette a tanszereidet ({TANSZER_AR} G).")
        else:
            if A["osztondij"] and ev == OSZTONDIJ_EV + 1:
                self.log("Véget ért a Roxforti Ösztöndíjprogram. Mostantól magadnak kell fizetned a tanszereket!")
            if pz["erszeny"] + pz["szef"] >= TANSZER_AR:
                e = min(pz["erszeny"], TANSZER_AR)
                pz["erszeny"] -= e
                pz["szef"] -= TANSZER_AR - e
                self.log(f"Megvetted a tanszereket: {TANSZER_AR} G (erszényből {e} G, széfből {TANSZER_AR - e} G).")
            else:
                pz["erszeny"] = pz["szef"] = 0
                self.hat({"okos": -6, "boldog": -6, "hirnev": -3})
                self.log("Nem volt elég pénzed a tanszerekre! Régi, kölcsönkapott könyvekből tanulsz. "
                         "(-6 Okosság, -6 Boldogság, -3 Hírnév)")


if __name__ == "__main__":
    root = tk.Tk()
    Jatek(root)
    root.mainloop()
