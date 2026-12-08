# Traductions des données d'outils (âge, plantes, langage, adoption, FAQ). Chiffres, liens et statuts viennent de content/outils.json.
# Après modification :  python3 content/i18n/outils_src.py
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

STADES = {
 "nl": [("Kitten", "Hij groeit snel en ontdekt de wereld: socialisatie is essentieel om er een zelfverzekerde volwassen kat van te maken."),
        ("Junior", "Het equivalent van de puberteit: hij bereikt zijn volwassen grootte en ontwikkelt zijn instincten."),
        ("Volwassen", "Hij is lichamelijk en in zijn gedrag volwassen."),
        ("Rijp", "Het equivalent van een mens van ongeveer 45 tot 55 jaar; vaak iets minder actief."),
        ("Senior", "Minder actief: een kattenbak met een lage rand of een loopplank naar zijn favoriete slaapplek kan helpen."),
        ("Supersenior", "Let op kleine gedragsveranderingen: ze kunnen erop wijzen dat er iets mis is.")],
 "en": [("Kitten", "It grows fast and discovers the world: socialisation is essential to raise a confident adult."),
        ("Junior", "The equivalent of adolescence: it reaches adult size and develops its instincts."),
        ("Adult", "It is physically and behaviourally mature."),
        ("Mature", "The equivalent of a human aged roughly 45 to 55; often a little less active."),
        ("Senior", "Less active: a low-sided litter tray or a ramp to its favourite bed can help."),
        ("Super senior", "Watch for small changes in behaviour: they can signal that something is wrong.")],
}

# (nom, alias, note) dans l'ordre de content/outils.json
PLANTES = {
 "nl": [
  ("Lelie (Lilium) en daglelie (Hemerocallis)", "paaslelie, tijgerlelie, oriëntaalse lelie, Stargazer", "Dodelijk voor katten volgens de ASPCA: zelfs een kleine hoeveelheid stuifmeel kan nierfalen veroorzaken. Verban ze uit huis, ook in boeketten."),
  ("Aronskelk / calla (Zantedeschia)", "calla, aronskelk", ""), ("Amaryllis", "ridderster", ""), ("Tulp", "tulpenbollen", ""),
  ("Narcis", "narcis, paasbloem", ""), ("Hyacint", "tuinhyacint", ""), ("Azalea / rododendron", "azalea, rododendron", ""),
  ("Cyclaam", "cyclamen", ""), ("Chrysant", "chrysanthemum", ""), ("Kerstster", "poinsettia", ""), ("Oleander", "laurierroos", ""),
  ("Palmvaren (Cycas)", "sagopalm, cycas", ""), ("Aloë vera", "aloë", ""), ("Pothos", "epipremnum, drakenklimop", ""),
  ("Philodendron", "", ""), ("Monstera", "gatenplant", ""), ("Dieffenbachia", "", ""), ("Lepelplant (Spathiphyllum)", "spathiphyllum, vredeslelie", ""),
  ("Vrouwentong (Sansevieria)", "sansevieria, slangenplant", ""), ("Drakenbloedboom (Dracaena)", "dracaena", ""),
  ("Treurvijg (Ficus benjamina)", "ficus", ""), ("Klimop (Hedera helix)", "hedera", ""), ("Kalanchoë", "", ""),
  ("Jadeplant (Crassula)", "crassula, geldboom", ""), ("Asparagusvaren", "asparagus", ""), ("Begonia", "", ""),
  ("Eucalyptus", "", ""), ("Lavendel", "", ""), ("Munt", "", ""), ("Peterselie", "", ""), ("Gardenia", "kaapse jasmijn", ""),
  ("Tradescantia", "vaderplant", ""),
  ("Graslelie (Chlorophytum)", "chlorophytum, groene graslelie", ""), ("Bostonvaren", "nephrolepis", ""),
  ("Vlinderorchidee (Phalaenopsis)", "orchidee", ""), ("Calathea / maranta", "pauwenplant, gebedsplant", ""),
  ("Goudpalm (Areca)", "dypsis, areca", ""), ("Dwergpalm (Chamaedorea)", "chamaedorea, bamboepalm", ""),
  ("Pachira", "geldboom, money tree", ""), ("Peperomia", "", ""), ("Haworthia", "zebracactus", ""),
  ("Kerstcactus (Schlumbergera)", "lijstcactus, paascactus", ""), ("Kaaps viooltje (Saintpaulia)", "saintpaulia", ""),
  ("Olifantenpoot (Beaucarnea)", "beaucarnea, ponytail", ""), ("Hoya", "wasbloem", ""), ("Pilea", "pannenkoekenplant", ""),
  ("Roos", "rozenstruik", ""), ("Zonnebloem", "", ""), ("Gerbera", "", ""), ("Hibiscus", "", ""), ("Basilicum", "", ""),
  ("Rozemarijn", "", ""), ("Tijm", "", "")],
 "en": [
  ("Lilies (Lilium) and daylilies (Hemerocallis)", "Easter lily, tiger lily, Oriental lily, Stargazer", "Deadly to cats according to the ASPCA: even a small amount of pollen can cause kidney failure. Keep them out of the house, including in bouquets."),
  ("Calla lily (Zantedeschia)", "arum lily", ""), ("Amaryllis", "belladonna lily", ""), ("Tulip", "tulip bulbs", ""),
  ("Daffodil / narcissus", "daffodil, narcissus", ""), ("Hyacinth", "garden hyacinth", ""), ("Azalea / rhododendron", "azalea, rhododendron", ""),
  ("Cyclamen", "", ""), ("Chrysanthemum", "mum, daisy", ""), ("Poinsettia", "Christmas star", ""), ("Oleander", "rose laurel", ""),
  ("Sago palm (Cycas)", "cycad, sago palm", ""), ("Aloe vera", "aloe", ""), ("Pothos", "devil’s ivy, epipremnum", ""),
  ("Philodendron", "", ""), ("Monstera", "Swiss cheese plant", ""), ("Dieffenbachia", "dumb cane", ""), ("Peace lily (Spathiphyllum)", "spathiphyllum", ""),
  ("Snake plant (Sansevieria)", "mother-in-law’s tongue", ""), ("Dracaena", "dragon tree, corn plant", ""),
  ("Weeping fig (Ficus benjamina)", "ficus", ""), ("English ivy (Hedera helix)", "ivy", ""), ("Kalanchoe", "", ""),
  ("Jade plant (Crassula)", "crassula, money plant", ""), ("Asparagus fern", "asparagus", ""), ("Begonia", "", ""),
  ("Eucalyptus", "", ""), ("Lavender", "", ""), ("Mint", "", ""), ("Parsley", "", ""), ("Gardenia", "Cape jasmine", ""),
  ("Tradescantia", "wandering dude, inch plant", ""),
  ("Spider plant (Chlorophytum)", "chlorophytum", ""), ("Boston fern", "nephrolepis", ""),
  ("Moth orchid (Phalaenopsis)", "orchid", ""), ("Calathea / maranta", "prayer plant", ""),
  ("Areca palm", "golden cane palm, dypsis", ""), ("Parlour palm (Chamaedorea)", "chamaedorea, bamboo palm", ""),
  ("Pachira", "money tree", ""), ("Peperomia", "", ""), ("Haworthia", "zebra plant", ""),
  ("Christmas cactus (Schlumbergera)", "Easter cactus", ""), ("African violet (Saintpaulia)", "saintpaulia", ""),
  ("Ponytail palm (Beaucarnea)", "beaucarnea, elephant’s foot", ""), ("Hoya", "wax plant", ""), ("Pilea", "Chinese money plant", ""),
  ("Rose", "rose bush", ""), ("Sunflower", "", ""), ("Gerbera", "Transvaal daisy", ""), ("Hibiscus", "", ""), ("Basil", "", ""),
  ("Rosemary", "", ""), ("Thyme", "", "")],
}

# (zone, signe, sens) dans l'ordre de content/outils.json
SIGNAUX = {
 "nl": [
  ("Staart", "Staart rechtop, puntje licht gekruld", "Een hartelijke begroeting: hij is blij je te zien."),
  ("Ogen", "Traag met de ogen knipperen", "Teken van een ontspannen kat die je vertrouwt. Antwoord met een trage knipper en draai je hoofd zachtjes weg."),
  ("Lichaam", "Soepel lichaam, gladde vacht, rustige ademhaling", "Hij voelt zich goed en veilig."),
  ("Oren", "Oren rechtop en naar voren", "Nieuwsgierigheid: iets heeft zijn aandacht getrokken."),
  ("Stem", "Spinnen", "Vaak een teken van welzijn… maar een kat kan ook spinnen als hij pijn heeft of gestrest is. Kijk naar de rest van het lichaam."),
  ("Lichaam", "Gehurkt, achterwerk dat heen en weer wiebelt", "Hij maakt zich klaar om te springen: tijd voor spel of jacht."),
  ("Lichaam", "Op de rug liggen", "Dat is niet altijd een uitnodiging om over zijn buik te aaien: de houding kan defensief zijn, met krabben en bijten als gevolg."),
  ("Lichaam", "Gespannen en ineengedoken, kop laag, staart tegen het lichaam", "Hij is ongerust. Laat hem naar zijn schuilplaats gaan zonder te forceren."),
  ("Oren", "Oren plat naar achteren", "Angst of ergernis: geef hem ruimte."),
  ("Ogen", "Heel grote pupillen", "Vaak een teken van angst of grote opwinding, afhankelijk van de situatie."),
  ("Blik", "Strakke, directe blik", "Tussen katten kan staren als uitdaging overkomen. Kijk liever indirect en knipper traag."),
  ("Stem", "Sissende ‘pss-pss’-geluiden", "Voor een kat lijken ze op blazen. Praat liever met een zachte, rustige stem.")],
 "en": [
  ("Tail", "Tail up, tip slightly curved", "A warm greeting: it’s happy to see you."),
  ("Eyes", "Slow blink", "A sign of a relaxed, trusting cat. Reply with a slow blink while gently turning your head away."),
  ("Body", "Relaxed body, smooth coat, calm breathing", "It feels good and safe."),
  ("Ears", "Ears up and facing forward", "Curiosity: something has caught its attention."),
  ("Voice", "Purring", "Often a sign of contentment… but a cat can also purr when it is in pain or stressed. Look at the rest of its body."),
  ("Body", "Crouched, hindquarters wiggling side to side", "It’s getting ready to pounce: time for play or hunting."),
  ("Body", "Lying on its back", "Not always an invitation for a belly rub: the position can be defensive, with claws and bites to follow."),
  ("Body", "Tense and hunched, head low, tail tucked in", "It’s worried. Let it retreat to its hiding place without forcing it."),
  ("Ears", "Ears flattened back", "Fear or irritation: give it space."),
  ("Eyes", "Very dilated pupils", "Often a sign of fear or strong excitement, depending on the context."),
  ("Gaze", "Fixed, direct stare", "Between cats, staring can be seen as a challenge. Use an indirect gaze and slow blinks instead."),
  ("Voice", "Hissing “pss-pss” sounds", "To a cat they sound like a hiss. Talk to it in a soft, calm voice instead.")],
}

ADOPTION = {
 "nl": [("Het materiaal", ["Aparte bakjes voor water en voer", "Een kattenbak en geschikte kattenbakvulling", "Een stevige krabpaal of krabplank", "Veilige plekjes in de hoogte", "Een mand en een schuilplaats", "Verzorgingsmateriaal (kam, borstel)", "Een stevige, goed verluchte transportmand", "Stevig speelgoed, zonder kleine onderdelen of loshangende draadjes"]),
        ("Een veilig huis", ["Ramen en deuren naar buiten dicht", "Nooit toegang tot het balkon voor een kitten", "Ruimtes achter meubels en huishoudtoestellen afsluiten", "Wasmachine, droogkast en kasten dichthouden", "Kabels en snoeren opbergen of beschermen", "Giftige planten weghalen (geen lelies in huis)", "Medicijnen en schoonmaakproducten achter slot", "Warme dranken buiten bereik houden", "Het deksel van het toilet dichtdoen"]),
        ("Gezondheid en formaliteiten in België", ["Een afspraak maken bij de dierenarts voor een check-up", "Vaccins, ontworming en vlooienbehandeling in orde", "Chip en registratie in CatID (verplicht in België)", "Sterilisatie: verplicht in Vlaanderen, Brussel en Wallonië (de termijnen verschillen per gewest)"]),
        ("De eerste dagen", ["Vóór de komst een dekentje met de geur van de kitten uitwisselen", "Begin met een rustige kamer voor hem", "In het begin niet te veel bezoek", "Hem de eerste weken binnen houden"])],
 "en": [("Supplies", ["Separate bowls for water and food", "A litter tray and suitable litter", "A sturdy scratching post", "Safe high-up spots", "A bed and a hiding place", "Grooming tools", "A sturdy, well-ventilated carrier", "Robust toys, with no small parts or dangling strings"]),
        ("Making your home safe", ["Keep windows and outside doors closed", "Never let a kitten onto the balcony", "Block gaps behind furniture and appliances", "Keep the washing machine, dryer and cupboards closed", "Tidy away or protect cables and wires", "Remove toxic plants (no lilies in the house)", "Lock away medicines and cleaning products", "Keep hot drinks out of reach", "Keep the toilet lid down"]),
        ("Health and formalities in Belgium", ["Book a check-up with the vet", "Vaccinations, worming and flea treatment up to date", "Microchip and registration in CatID (compulsory in Belgium)", "Neutering: compulsory in Flanders, Brussels and Wallonia (deadlines vary by region)"]),
        ("The first days", ["Swap a blanket carrying the kitten’s scent before it arrives", "Set up a quiet room for it to start with", "Avoid lots of visitors at first", "Keep it indoors for the first few weeks"])],
}

SOURCES = {
 "nl": {"International Cat Care — How to tell your cat's age in human years": "International Cat Care — How to tell your cat's age in human years (Engels)",
        "ASPCA — Liste des plantes toxiques et non toxiques pour les chats": "ASPCA — Lijst van giftige en niet-giftige planten voor katten (Engels)",
        "ASPCA — Fleurs et plantes toxiques : l’avis des experts": "ASPCA — Giftige bloemen en planten: het advies van experts (Engels)",
        "Cats Protection — Comprendre le langage corporel du chat": "Cats Protection — De lichaamstaal van katten begrijpen (Engels)",
        "RSPCA — « Que me dit mon chat ? »": "RSPCA — ‘Wat vertelt mijn kat me?’ (Engels)",
        "Université d’Édimbourg (école vétérinaire) — Feline body language (PDF)": "Universiteit van Edinburgh (diergeneeskunde) — Feline body language (pdf, Engels)",
        "Petplan × Nicky Trevorrow (Cats Protection) — Understanding cat body language": "Petplan × Nicky Trevorrow (Cats Protection) — Understanding cat body language (Engels)",
        "Cats Protection — Accueillir un chaton : la liste essentielle": "Cats Protection — Een kitten verwelkomen: de basislijst (Engels)",
        "Cats Protection — Préparer la maison pour un chat": "Cats Protection — Je huis klaarmaken voor een kat (Engels)",
        "Vlaanderen.be — Verplichte sterilisatie van katten": "Vlaanderen.be — Verplichte sterilisatie van katten",
        "Vlaanderen.be — Identificatie en registratie van katten": "Vlaanderen.be — Identificatie en registratie van katten",
        "Bruxelles Environnement — Stériliser et identifier son chat": "Leefmilieu Brussel — Je kat steriliseren en identificeren (Franstalige pagina)",
        "Wallonie — Identifier et enregistrer son chien ou son chat": "Wallonië — Je hond of kat identificeren en registreren (Franstalige pagina)"},
 "en": {"International Cat Care — How to tell your cat's age in human years": "International Cat Care — How to tell your cat's age in human years",
        "ASPCA — Liste des plantes toxiques et non toxiques pour les chats": "ASPCA — Toxic and non-toxic plants list for cats",
        "ASPCA — Fleurs et plantes toxiques : l’avis des experts": "ASPCA — Toxic flowers and plants: our experts explain",
        "Cats Protection — Comprendre le langage corporel du chat": "Cats Protection — Understanding cat body language",
        "RSPCA — « Que me dit mon chat ? »": "RSPCA — “What is my cat telling me?”",
        "Université d’Édimbourg (école vétérinaire) — Feline body language (PDF)": "University of Edinburgh (vet school) — Feline body language (PDF)",
        "Petplan × Nicky Trevorrow (Cats Protection) — Understanding cat body language": "Petplan × Nicky Trevorrow (Cats Protection) — Understanding cat body language",
        "Cats Protection — Accueillir un chaton : la liste essentielle": "Cats Protection — Bringing a new kitten home: the essentials",
        "Cats Protection — Préparer la maison pour un chat": "Cats Protection — Preparing your home for a cat",
        "Vlaanderen.be — Verplichte sterilisatie van katten": "Vlaanderen.be — Compulsory neutering of cats (in Dutch)",
        "Vlaanderen.be — Identificatie en registratie van katten": "Vlaanderen.be — Identification and registration of cats (in Dutch)",
        "Bruxelles Environnement — Stériliser et identifier son chat": "Brussels Environment — Neutering and identifying your cat (in French)",
        "Wallonie — Identifier et enregistrer son chien ou son chat": "Wallonia — Identifying and registering your dog or cat (in French)"},
}

FAQ = {
 "nl": [
  ("Is één kattenjaar zeven mensenjaren?", "Nee. Volgens International Cat Care komt een kat van één jaar overeen met een mens van ongeveer 15, een kat van 2 jaar met 24 jaar, en daarna tel je ongeveer 4 jaar per jaar bij. Probeer onze leeftijdscalculator."),
  ("Zijn lelies echt gevaarlijk voor katten?", "Ja. Volgens de ASPCA kunnen lelies (Lilium) en daglelies dodelijk zijn voor katten; zelfs een beetje stuifmeel kan nierfalen veroorzaken. Bij contact: bel meteen je dierenarts."),
  ("Waarom knippert mijn kat traag met zijn ogen naar mij?", "Dat is een teken van ontspanning en vertrouwen. Je kunt antwoorden met een trage knipper terwijl je je hoofd zachtjes wegdraait."),
  ("Is een spinnende kat altijd tevreden?", "Niet altijd. Spinnen gaat vaak samen met welzijn, maar een kat kan ook spinnen als hij pijn heeft of gestrest is. Kijk naar de rest van zijn lichaam."),
  ("Hoeveel kattenbakken heb je nodig met meerdere katten?", "De gangbare richtlijn is één bak per kat, plus één, op verschillende plaatsen in huis."),
  ("Waar zet je het drinkbakje?", "Op een rustige plek, uit de buurt van de kattenbak en, als het kan, van het voer. Met meerdere katten zorg je voor meerdere drinkplekken."),
  ("Is een chip verplicht in België?", "Ja: in België moeten katten gechipt en geregistreerd zijn in CatID. In Vlaanderen en in Brussel gebeurt de registratie vóór 12 weken. Sterilisatie is ook verplicht in de drie gewesten (in Brussel vóór 6 maanden). Controleer de precieze regels van je gewest."),
  ("Is de Sphynx een kat zonder allergie?", "Nee. Volgens TICA is de Sphynx niet hypoallergeen: sommige mensen met een allergie reageren minder, anderen reageren toch. Een test ter plaatse vóór de adoptie is onmisbaar."),
  ("Welk ras kies je voor een appartement?", "Dat hangt af van je levensritme: hoe vaak je thuis bent, zin in spelen, tijd om te borstelen. Onze test vergelijkt je antwoorden met de officiële rasprofielen."),
  ("Moet je een nieuwe kat in het begin binnen houden?", "Ja, een paar weken: zo went hij aan zijn nieuwe huis en laat hij er zijn geur achter, wat hem helpt de weg terug te vinden als hij later naar buiten gaat.")],
 "en": [
  ("Is one cat year seven human years?", "No. According to International Cat Care, a one-year-old cat is equivalent to a human of about 15, a two-year-old cat to 24, then you add about 4 years for each year. Try our age calculator."),
  ("Are lilies really dangerous for cats?", "Yes. The ASPCA states that lilies (Lilium) and daylilies can be fatal to cats; even a little pollen can cause kidney failure. If there is any contact, call your vet immediately."),
  ("Why does my cat slow-blink at me?", "It’s a sign of relaxation and trust. You can reply with a slow blink while gently turning your head away."),
  ("Is a purring cat always happy?", "Not always. Purring often goes with contentment, but a cat can also purr when it is in pain or stressed. Look at the rest of its body."),
  ("How many litter trays do you need with several cats?", "The usual guide is one tray per cat, plus one, placed in different parts of the home."),
  ("Where should the water bowl go?", "Somewhere quiet, away from the litter tray and, if possible, from the food. With several cats, provide several water points."),
  ("Is microchipping compulsory in Belgium?", "Yes: in Belgium, cats must be microchipped and registered in CatID. In Flanders and Brussels, registration must happen before 12 weeks. Neutering is also compulsory in all three regions (in Brussels, before 6 months). Check the exact rules for your region."),
  ("Is the Sphynx an allergy-free cat?", "No. According to TICA, the Sphynx is not hypoallergenic: some people with allergies react less, others still react. Spending time with the cat before adopting is essential."),
  ("Which breed is best for a flat?", "It depends on your lifestyle: how often you’re home, how much play you want, time for brushing. Our quiz compares your answers with the official breed profiles."),
  ("Should a new cat be kept indoors at first?", "Yes, for a few weeks: it gets used to its new home and leaves its scent there, which helps it find its way back once it goes outside.")],
}

if __name__ == "__main__":
    base = json.loads((ROOT / "content/outils.json").read_text(encoding="utf-8"))
    assert len(base["plantes"]["liste"]) == len(PLANTES["nl"]) == len(PLANTES["en"])
    assert len(base["faq"]) == len(FAQ["nl"]) == len(FAQ["en"])
    for lang in ("nl", "en"):
        d = json.loads(json.dumps(base))
        for st, (nom, txt) in zip(d["age"]["stades"], STADES[lang]): st["nom"], st["txt"] = nom, txt
        for p, (nom, alias, note) in zip(d["plantes"]["liste"], PLANTES[lang]):
            p["nom"], p["alias"] = nom, alias
            if "note" in p: p["note"] = note
        for s, (zone, signe, sens) in zip(d["langage"]["signaux"], SIGNAUX[lang]): s["zone"], s["signe"], s["sens"] = zone, signe, sens
        assert len(d["adoption"]["groupes"]) == len(ADOPTION[lang])
        for g, (titre, items) in zip(d["adoption"]["groupes"], ADOPTION[lang]):
            assert len(g["items"]) == len(items), titre
            g["titre"], g["items"] = titre, items
        for f, (q, r) in zip(d["faq"], FAQ[lang]): f["q"], f["r"] = q, r
        for grp in (d["age"]["source"],) + tuple(d["plantes"]["sources"]) + tuple(d["langage"]["sources"]) + tuple(d["adoption"]["sources"]):
            grp["titre"] = SOURCES[lang][grp["titre"]]
        p = ROOT / "content/i18n" / lang / "outils.json"; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("outils.json NL + EN : OK")
