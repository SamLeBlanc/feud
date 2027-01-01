"""Standardize family towns (ff_family.Location) to "City, ST" (Sam's request, 2026-12-24).

    feud_env\\Scripts\\python.exe python\\town_standardize.py            # writes python/towns/family_town.csv, prints what is flagged
    feud_env\\Scripts\\python.exe python\\town_standardize.py --write    # also replaces Supabase table ff_family_town

ff_family is only read. The result goes to its own table, ff_family_town (one row per FamilyID + DataVersion), because the
v2 import (v2/v2_06_supabase.py) rewrites ff_family's v2 rows and would drop extra columns. Re-run after new families are
imported: every Location is worked out again from the rules below, so the table always matches ff_family.

Columns: FamilyID, DataVersion, Location_Raw (as Bobby wrote it), City, State (two-letter code, DC for Washington),
Town ("City, ST"; "" when there is no place), Town_Note (where the family is originally from, or what the field held when
it is not a town), Town_Flag ("" = sure; otherwise why it is a guess: Sam can check those), Town_Source ("Bobby", or
"captions" when Bobby wrote no town and the town comes from Steve's introduction in the YouTube TV captions), Caption_Town
(Bobby + captions: Bobby's city, with the state Steve says, when Bobby wrote no state), Caption_Town
(the town Steve says, standardized, whatever Bobby wrote; blank without captions). A Bobby town that Steve contradicts is
flagged "Steve says ...". The captions are read by yttv/caption_review/intro_check.py; run that first.

How a Location is read, in order:
  1. "X; orig. from Y": the town is X and the note says "Originally from Y". With only "orig. from Y", the town is Y when
     Y is a US place (Sam's choice); a foreign origin leaves the town blank.
  2. Bobby's city codes (CHI, BKN, K.C., ...) become the city, and a state written after them is kept (PHI, MS is
     Philadelphia, MS).
  3. Spelling fixes for known misspellings (FIX), then Ft./Mt. are spelled out (Fort, Mount).
  4. No state: the state of the best-known city with that name (NO_STATE). Names shared by big cities in two states are
     flagged.
  5. Anything not covered keeps the city as written and is flagged "not recognized".
"""
import csv, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "towns", "family_town.csv")

STATES = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK "
             "OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())

# Bobby's codes for big cities: code -> (city, default state)
CODES = {
    "ATL": ("Atlanta", "GA"), "BAL": ("Baltimore", "MD"), "BIR": ("Birmingham", "AL"), "BKN": ("Brooklyn", "NY"),
    "BNX": ("Bronx", "NY"), "BOS": ("Boston", "MA"), "BUF": ("Buffalo", "NY"), "CHI": ("Chicago", "IL"),
    "CIN": ("Cincinnati", "OH"), "CLE": ("Cleveland", "OH"), "CLE Heights": ("Cleveland Heights", "OH"),
    "East CLE": ("East Cleveland", "OH"), "D.C.": ("Washington", "DC"), "Washington D.C.": ("Washington", "DC"),
    "DAL": ("Dallas", "TX"), "DEN": ("Denver", "CO"), "DET": ("Detroit", "MI"), "East STL": ("East St. Louis", "IL"),
    "HOU": ("Houston", "TX"), "IND": ("Indianapolis", "IN"), "JAX": ("Jacksonville", "FL"), "K.C.": ("Kansas City", "MO"),
    "L.A.": ("Los Angeles", "CA"), "LOU": ("Louisville", "KY"), "MEM": ("Memphis", "TN"), "MIA": ("Miami", "FL"),
    "MIL": ("Milwaukee", "WI"), "MIN": ("Minneapolis", "MN"), "N.O.": ("New Orleans", "LA"), "NSH": ("Nashville", "TN"),
    "NYC": ("New York", "NY"), "OAK": ("Oakland", "CA"), "OKC": ("Oklahoma City", "OK"), "ORL": ("Orlando", "FL"),
    "PHI": ("Philadelphia", "PA"), "South PHI": ("Philadelphia", "PA"), "PHX": ("Phoenix", "AZ"), "PIT": ("Pittsburgh", "PA"),
    "POR": ("Portland", "OR"), "S.D.": ("San Diego", "CA"), "S.F.": ("San Francisco", "CA"), "SAC": ("Sacramento", "CA"),
    "SEA": ("Seattle", "WA"), "SLC": ("Salt Lake City", "UT"), "STL": ("St. Louis", "MO"), "SYR": ("Syracuse", "NY"),
    "TAM": ("Tampa", "FL"), "Vegas": ("Las Vegas", "NV"),
}
# a code with a state Bobby wrote that is not the code's own: worth a look
CODE_STATE_FLAG = {("MEM", "TX"): "Memphis, TX is a small town; Bobby may have meant Memphis, TN"}

# misspellings and old spellings: (city, state or "") -> (city, state, flag)
FIX = {
    ("Ackworth", ""): ("Acworth", "GA", ""), ("Ackworth", "GA"): ("Acworth", "GA", ""),
    ("Agora Hills", "CA"): ("Agoura Hills", "CA", ""), ("Berkley Heights", "NJ"): ("Berkeley Heights", "NJ", ""),
    ("Broomville", "CO"): ("Broomfield", "CO", "guess: no Broomville in Colorado"),
    ("Centerville", "VA"): ("Centreville", "VA", ""), ("Claremont", "FL"): ("Clermont", "FL", ""),
    ("Claremont", "GA"): ("Clermont", "GA", ""), ("Coeur D'Alene", "ID"): ("Coeur d'Alene", "ID", ""),
    ("Columbua", "GA"): ("Columbus", "GA", ""), ("Cummings", "GA"): ("Cumming", "GA", ""),
    ("Cyprus", "CA"): ("Cypress", "CA", ""), ("DiBoll", "TX"): ("Diboll", "TX", ""),
    ("Fairborn", "GA"): ("Fairburn", "GA", ""), ("Farm River", "MA"): ("Fall River", "MA", "guess"),
    ("Forrestville", "MD"): ("Forestville", "MD", ""), ("Freemont", "CA"): ("Fremont", "CA", ""),
    ("Ft. Mills", "SC"): ("Fort Mill", "SC", ""), ("Gillberts", "IL"): ("Gilberts", "IL", ""),
    ("Haywood", "CA"): ("Hayward", "CA", ""), ("Linwood", "CA"): ("Lynwood", "CA", ""),
    ("Lorraine", "OH"): ("Lorain", "OH", ""), ("Marino Valley", "CA"): ("Moreno Valley", "CA", ""),
    ("Merillville", "IN"): ("Merrillville", "IN", ""), ("Newcastle", "DE"): ("New Castle", "DE", ""),
    ("Newcastle", "PA"): ("New Castle", "PA", ""), ("Newman", "GA"): ("Newnan", "GA", ""),
    ("Oleatha", "KS"): ("Olathe", "KS", ""), ("Pittsburgh", "CA"): ("Pittsburg", "CA", ""),
    ("Radcliffe", "KY"): ("Radcliff", "KY", ""), ("Rockville Center", "NY"): ("Rockville Centre", "NY", ""),
    ("Rocky Mountain", "NC"): ("Rocky Mount", "NC", ""), ("Sea Side", "CA"): ("Seaside", "CA", ""),
    ("Smyra", "TN"): ("Smyrna", "TN", ""), ("Stone Mtn.", "GA"): ("Stone Mountain", "GA", ""),
    ("Sugarland", ""): ("Sugar Land", "TX", ""), ("Summerset", "MA"): ("Somerset", "MA", ""),
    ("Swanee", "GA"): ("Suwanee", "GA", ""), ("Tallahoosa", "GA"): ("Tallapoosa", "GA", ""),
    ("Thubodeaux", "LA"): ("Thibodaux", "LA", ""), ("Valejo", ""): ("Vallejo", "CA", ""),
    ("Vermillion", "OH"): ("Vermilion", "OH", ""), ("Warner-Robins", "GA"): ("Warner Robins", "GA", ""),
    ("Belleview", "IL"): ("Belleville", "IL", "guess: no Belleview in Illinois"),
    ("Marlboro", "MD"): ("Upper Marlboro", "MD", "guess: Marlboro, MD usually means Upper Marlboro"),
    ("Perry Home", "MD"): ("Perry Hall", "MD", "guess: no Perry Home in Maryland"),
    ("Orange Co.", ""): ("Orange County", "CA", "a county, not a city"),
    ("Orange County", ""): ("Orange County", "CA", "a county, not a city"),
    # found in the hand check of every town (2026-12-24)
    ("Windfield", "AL"): ("Winfield", "AL", ""), ("Centerville", "IL"): ("Centreville", "IL", ""),
}
# real but unusual or unclear places, kept as written and flagged for a look
ODD = {
    ("Little Town", "NJ"): "no Little Town in New Jersey found", ("Longboro", "MA"): "no Longboro in Massachusetts found",
    ("Newcastle", "MA"): "no Newcastle in Massachusetts found", ("Big Salem", "PA"): "no Big Salem in Pennsylvania found",
    ("Dinmore", "MI"): "no Dinmore in Michigan found", ("Long Switch", "MS"): "no Long Switch in Mississippi found",
    ("Callaway", "NJ"): "no Callaway in New Jersey found", ("Vine City", "KY"): "no Vine City in Kentucky found",
    ("Singer", "WI"): "no Singer in Wisconsin found", ("Pikeville", "GA"): "no Pikeville in Georgia found",
    ("Wellington", "NC"): "no Wellington in North Carolina found", ("Oakland", "KS"): "Oakland is a Topeka neighborhood",
    ("Summerton", "AZ"): "no Summerton in Arizona found (Somerton?)", ("Victor", "CA"): "Victor or Victorville?",
    ("Inland Empire", "CA"): "a region, not a city", ("Ewa", "HI"): "Ewa or Ewa Beach?",
    ("Kahala", "HI"): "a Honolulu neighborhood", ("Silicon Valley", "CA"): "a region, not a city",
    ("Coleman", "AL"): "no Coleman in Alabama found", ("Avoca", "IL"): "only a township in Illinois, no town",
    ("New England", "GA"): "a very small community in Georgia; check",
}
# no state written: city -> (state, flag). States are those of the best-known city with the name.
NO_STATE = {
    "Akron": "OH", "Albany": ("NY", "Albany, GA is also possible"), "Albuquerque": "NM", "Alpharetta": "GA", "Ames": "IA",
    "Anaheim Hills": "CA", "Anchorage": "AK", "Ann Arbor": "MI", "Annapolis": "MD",
    "Athens": ("GA", "Athens, GA or another Athens"), "Atlantic City": "NJ", "Augusta": "GA",
    "Aurora": ("CO", "Aurora, IL is also possible"), "Austin": "TX", "Baltimore": "MD", "Baton Rouge": "LA",
    "Beaverton": "OR", "Biloxi": "MS", "Birmingham": "AL", "Boise": "ID", "Boulder": "CO",
    "Bowling Green": ("KY", "Bowling Green, OH is also possible"), "Brentwood": ("TN", "Brentwood, CA and NY are also possible"),
    "Broken Arrow": "OK", "Burbank": "CA", "Canyon Lake": ("CA", "Canyon Lake, TX is also possible"), "Carlsbad": "CA",
    "Cedar Park": "TX", "Cedar Rapids": "IA", "Chandler": "AZ", "Charlotte": "NC", "Chattanooga": "TN", "Chino": "CA",
    "Chino Hills": "CA", "Coconut Creek": "FL", "Columbus": ("OH", "Columbus, GA is also possible"), "Compton": "CA",
    "Coral Springs": "FL", "Corona": "CA", "Costa Mesa": "CA", "Covina": "CA", "Culver City": "CA", "Dayton": "OH",
    "DeSoto": "TX", "Decatur": ("GA", "Decatur, AL and IL are also possible"), "Des Moines": "IA", "Diamond Bar": "CA",
    "Douglasville": "GA", "Dover": ("DE", "another Dover is possible"), "Dubuque": "IA", "East Palo Alto": "CA",
    "El Paso": "TX", "Fargo": "ND", "Fontana": "CA", "Fresno": "CA", "Frisco": "TX", "Fort Lauderdale": "FL",
    "Fort Myers": "FL", "Fort Wayne": "IN", "Fort Worth": "TX", "Gainesville": ("FL", "Gainesville, GA is also possible"),
    "Gary": "IN", "Gilbert": "AZ", "Glendale": ("CA", "Glendale, AZ is also possible"), "Grand Rapids": "MI",
    "Hattiesburg": "MS", "Honolulu": "HI", "Huntington Beach": "CA", "Huntsville": "AL", "Indianapolis": "IN",
    "Jacksonville": "FL", "Kailua": "HI", "Kaneohe": "HI", "Kennesaw": "GA", "Kenosha": "WI", "Knoxville": "TN",
    "Lawrenceville": "GA", "Lincoln": "NE", "Little Rock": "AR", "Loganville": "GA", "Long Beach": "CA",
    "Long Island": ("NY", "a region, not a city"), "Louisville": "KY", "Lubbock": "TX", "Manhattan Beach": "CA", "Mapleton": ("UT", "guess"),
    "Marietta": "GA", "McDonough": "GA", "Mesa": "AZ", "Miami": "FL", "Mobile": "AL", "Modesto": "CA",
    "Montgomery": "AL", "Moreno Valley": "CA", "Morgantown": "WV", "Murrieta": "CA", "Myrtle Beach": "SC",
    "Naperville": "IL", "New Orleans": "LA", "Newport Beach": "CA", "Newport News": "VA", "Norfolk": "VA",
    "North Little Rock": "AR", "Northridge": "CA", "Omaha": "NE", "Orem": "UT", "Oshkosh": "WI", "Overland Park": "KS",
    "Palmdale": "CA", "Pasadena": ("CA", "Pasadena, TX is also possible"), "Peachtree City": "GA",
    "Peachtree Corners": "GA", "Pensacola": "FL", "Plano": "TX", "Pomona": "CA", "Providence": "RI", "Provo": "UT",
    "Queens": "NY", "Raleigh": "NC", "Rancho Cucamonga": "CA", "Riverside": "CA", "Roswell": ("GA", "Roswell, NM is also possible"),
    "Rowland Heights": "CA", "Saginaw": "MI", "Salt Lake City": "UT", "San Antonio": "TX", "San Diego": "CA",
    "San Fernando": "CA", "San Jose": "CA", "San Ramon": "CA", "Santa Ana": "CA", "Santa Barbara": "CA",
    "Santa Clarita": "CA", "Santa Rosa": "CA", "Savannah": "GA", "Scottsdale": "AZ", "Searcy": "AR", "Shreveport": "LA",
    "Silicon Valley": ("CA", "a region, not a city"), "Silver Spring": "MD", "Simi Valley": "CA", "Sioux Falls": "SD",
    "St. Paul": "MN", "Staten Island": "NY", "Stillwater": ("OK", "Stillwater, MN is also possible"), "Stockbridge": "GA",
    "Stockton": "CA", "Summerville": ("SC", "Summerville, GA is also possible"), "Surprise": "AZ", "Tacoma": "WA",
    "Talladega": "AL", "Tallahassee": "FL", "Temecula": "CA", "Toledo": "OH", "Topeka": "KS", "Torrance": "CA",
    "Trenton": "NJ", "Tucson": "AZ", "Tulsa": "OK", "Vallejo": "CA", "Van Nuys": "CA", "Villa Rica": "GA",
    "Waianae": "HI", "Wake Forest": "NC", "West Chester": ("PA", "West Chester, OH is also possible"),
    "West Covina": "CA", "West Des Moines": "IA", "Westerville": "OH", "Wheaton": "IL", "Wichita": "KS",
    "Wilmington": ("DE", "Wilmington, NC is also possible"), "Winston-Salem": "NC", "Woodland Hills": "CA",
    "Worcester": "MA", "Yonkers": "NY", "Yorba Linda": "CA", "Brooklyn": "NY", "Bronx": "NY",
}
# not a place: the Location field holds an organization (a charity the family played for)
NOT_A_PLACE = {"Big Brothers, Big Sisters", "Douglas Bros. Foundation", "Lawrence Group", "UCLA Rape Crisis Center"}
# a whole Location that needs a flag the rules can't give it
RAW_FLAG = {"CLE; orig. from Athens, GA": "Cleveland, OH assumed; with roots in Georgia, Cleveland, GA is possible"}
FOREIGN = {"India", "Haiti", "Nigeria", "Lebanon", "Sierra Leone, West Africa"}


def spell(city):
    city = re.sub(r"^Ft\.? ", "Fort ", city)
    return re.sub(r"^Mt\.? ", "Mount ", city)


def place(text):
    """'City, ST' / 'City' / a code -> (city, state, flag); city '' when it is not a US place"""
    t = text.strip()
    if t in FOREIGN:
        return "", "", ""
    m = re.match(r"^(.*?),\s*([A-Z]{2}|D\.C\.?)$", t)
    city, st = (m.group(1).strip(), "DC" if m.group(2).startswith("D.") else m.group(2)) if m else (t, "")
    if city == "Washington" and st == "DC":
        return "Washington", "DC", ""
    if city in CODES:
        c, s = CODES[city]
        flag = CODE_STATE_FLAG.get((city, st), "")
        return c, st or s, flag or ("" if st or city not in ("K.C.",) else "Kansas City, KS is also possible")
    if (city, st) in FIX:
        return FIX[(city, st)]
    if (city, st) in ODD:
        return city, st, ODD[(city, st)]
    city = spell(city)
    if (city, st) in FIX:
        return FIX[(city, st)]
    if st:
        return city, st, ("" if st in STATES else f"unknown state {st}")
    if city in STATES:  # a bare state, no city
        return "", city, "state only"
    if city in NO_STATE:
        v = NO_STATE[city]
        return (city, v, "") if isinstance(v, str) else (city, v[0], v[1])
    return city, "", "not recognized"


def standardize(loc):
    """-> dict(City, State, Town, Town_Note, Town_Flag)"""
    raw = (loc or "").strip()
    out = dict(City="", State="", Town="", Town_Note="", Town_Flag="")
    if not raw:
        return out
    if raw in NOT_A_PLACE:
        return dict(out, Town_Note=f"Location holds an organization, not a town: {raw}", Town_Flag="not a town")
    now, origin = raw, ""
    m = re.match(r"^(.*?);?\s*orig\.? from (.+)$", raw, re.I)
    if m:
        now, origin = m.group(1).strip().rstrip(";").strip(), m.group(2).strip()
    m = re.match(r"^(.*?)-\s*(.+ family)$", now)  # 'Laurel, MS- Lebanese family'
    note = ""
    if m:
        now, note = m.group(1).strip(), m.group(2).strip()
    if origin:
        oc, os_, of = place(origin)
        where = f"{oc}, {os_}" if oc and os_ else (oc or origin)
        note = (note + "; " if note else "") + f"Originally from {where}"
        if not now:  # only an origin: the town is that origin when it is a US place (Sam, 2026-12-24)
            if not oc:
                return dict(out, Town_Note=note)
            return dict(City=oc, State=os_, Town=f"{oc}, {os_}" if os_ else oc, Town_Note=note,
                        Town_Flag=("town taken from where they are originally from" + (f"; {of}" if of else "")))
    c, s, f = place(now)
    f = RAW_FLAG.get(raw, f)
    return dict(City=c, State=s, Town=f"{c}, {s}" if c and s else c, Town_Note=note, Town_Flag=f)


# --- towns from Steve's introductions in the YouTube TV captions (yttv/caption_review/intro_check.csv) ---
CAPTION_FILE = os.path.join(HERE, "..", "yttv", "caption_review", "intro_check.csv")
STATE_NAMES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Cali": "CA", "Colorado": "CO",
    "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA", "G.A": "GA", "Hawaii": "HI", "Idaho": "ID",
    "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME",
    "Maryland": "MD", "Massachusetts": "MA", "Mass": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ",
    "New Mexico": "NM", "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK",
    "Oregon": "OR", "Pennsylvania": "PA", "P.A": "PA", "Pa": "PA", "Rhode Island": "RI", "South Carolina": "SC",
    "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA",
    "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY", "D.C": "DC", "Dc": "DC",
}
NICK = {"Our Nation's Capital": "Washington", "Our Nation'S Capital": "Washington", "Hotlanta": "Atlanta", "L.A.": "Los Angeles", "L.A": "Los Angeles", "Philly": "Philadelphia", "Oaktown": "Oakland"}
LEAD = re.compile(r"^(right here in|right here,|right up the road in|right up the road,|right here|straight out of|"
                  r"the boogie[- ]down|my hometown of|hometown of|hometown|beautiful|sunny|the great state of|the)\s*", re.I)


def caption_town(said):
    """Steve's 'from PLACE, STATE' as intro_check.py read it -> (city, state) or None when it is not clearly a town"""
    if not said or ", " not in said:
        return None
    city, st = [x.strip() for x in said.rsplit(", ", 1)]
    for _ in range(2):
        city = LEAD.sub("", city).strip(" ,-")
    if "-" in city and re.search(r"-\s*-|--", city):  # 'Philly--Philadelphia'
        parts = [NICK.get(x.strip(" -"), x.strip(" -")) for x in re.split(r"-+", city) if x.strip(" -")]
        city = max(parts, key=len)
    city = NICK.get(city, city).replace("East. ", "East ")
    if city == "Washington" and st in ("Washington", "D.C", "Dc", "DC"):
        return ("Washington", "DC")
    if st in STATE_NAMES:
        st = STATE_NAMES[st]
    elif NICK.get(st, st) in NO_STATE and isinstance(NO_STATE[NICK.get(st, st)], str):  # 'The Motor City, Detroit'
        city, st = NICK.get(st, st), NO_STATE[NICK.get(st, st)]
    else:
        return None
    if not city or len(city) > 30 or not re.match(r"^[A-Z][A-Za-z .'\-]+$", city):
        return None
    c, s2, _ = place(f"{city}, {st}")
    return (c, s2) if c else None


def caption_towns():
    """FamilyID, DataVersion -> (Town, how many of the family's intros said it, how many intros named a town)"""
    from collections import Counter, defaultdict
    if not os.path.exists(CAPTION_FILE):
        return {}
    said = defaultdict(Counter)
    for r in csv.DictReader(open(CAPTION_FILE, encoding="utf-8")):
        if r["Day_Check"] == "weak":
            continue
        t = caption_town(r["Town_Said"])
        if t:
            said[(float(r["FamilyID"]), r["DataVersion"])][f"{t[0]}, {t[1]}"] += 1
    return {k: (c.most_common(1)[0][0], c.most_common(1)[0][1], sum(c.values())) for k, c in said.items()}


# caption towns read by hand (2026-12-29): FamilyID, Caption_Town, Flag, Heard. These win over intro_check.csv; an empty
# Caption_Town means the captions disagree or were misheard, so nothing is filled in. Where the town differs from
# Bobby's, his stays and the family is in towns/town_conflicts.csv (Supabase ff_family_town_conflict).
CHECKED_FILE = os.path.join(HERE, "towns", "caption_towns_checked.csv")


def checked_towns():
    """FamilyID -> (town or '', flag)"""
    if not os.path.exists(CHECKED_FILE):
        return {}
    return {float(r["FamilyID"]): (r["Caption_Town"], r["Flag"]) for r in csv.DictReader(open(CHECKED_FILE, encoding="utf-8"))}


def load():
    import psycopg2
    from dotenv import dotenv_values
    e = dotenv_values(os.path.join(HERE, ".env"))
    con = psycopg2.connect(host=e["MUFL_HOST"], port=e["MUFL_PORT"], dbname=e["MUFL"], user=e["MUFL_USER"], password=e["MUFL_PW"])
    return con


def main(write=False):
    con = load()
    cur = con.cursor()
    cur.execute('select "FamilyID", "DataVersion", "Location" from ff_family order by "FamilyID", "DataVersion"')
    rows = []
    caps = caption_towns()
    checked = checked_towns()
    fetched = cur.fetchall()
    # Bobby's spelling of each city, to correct the captions' spelling ('Mcpherson' -> 'McPherson')
    bobby_city = {}
    for fid, ver, loc in fetched:
        d = standardize(loc)
        if d["City"] and d["State"]:
            bobby_city.setdefault((d["City"].lower(), d["State"]), d["City"])
    def fix_case(t):
        c, st = t.rsplit(", ", 1)
        return f"{bobby_city.get((c.lower(), st), c)}, {st}", (c.lower(), st) in bobby_city
    for fid, ver, loc in fetched:
        r = dict(FamilyID=float(fid), DataVersion=ver, Location_Raw=(loc or "").strip(), **standardize(loc))
        hand = checked.get(float(fid))
        ct = caps.get((float(fid), ver)) if hand is None else (hand[0], 1, 1) if hand[0] else None
        known = True
        if ct and hand is None:
            t, known = fix_case(ct[0])
            ct = (t,) + ct[1:]
        r["Caption_Town"] = ct[0] if ct else ""
        r["Town_Source"] = "Bobby" if r["Town"] else ""
        if hand and hand[1] and not r["Location_Raw"] and not ct:
            r["Town_Flag"] = hand[1]
        if ct and (not r["Location_Raw"] or (not r["Town"] and r["Town_Note"].startswith("Originally from"))):
            # Bobby wrote no town: use the one Steve says in the family's introduction
            c, st = ct[0].rsplit(", ", 1)
            flags = [] if known else ["spelling from captions: no Bobby town has it"]
            if hand and hand[1]:
                flags.append(hand[1])
            if ct[1] != ct[2]:
                flags.append(f"captions name {ct[2] - ct[1]} other town(s) for this family")
            r.update(City=c, State=st, Town=ct[0], Town_Source="captions", Town_Flag="; ".join(flags))
        elif ct and r["Town"] and ct[0] != r["Town"] and not re.search(r",\s*[A-Z]{2}$", r["Location_Raw"]) \
                and ct[0].rsplit(", ", 1)[0].lower() == r["City"].lower():
            # Bobby gave the city with no state and the state was guessed: Steve's state wins
            st = ct[0].rsplit(", ", 1)[1]
            r.update(State=st, Town=f"{r['City']}, {st}", Town_Source="Bobby + captions",
                     Town_Flag="state from Steve's introduction (Bobby wrote no state)")
        elif ct and r["Town"] and ct[0] != r["Town"]:
            r["Town_Flag"] = (r["Town_Flag"] + "; " if r["Town_Flag"] else "") + f"Steve says {ct[0]}"
        rows.append(r)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cols = ["FamilyID", "DataVersion", "Location_Raw", "City", "State", "Town", "Town_Note", "Town_Flag", "Town_Source",
            "Caption_Town"]
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    have = [r for r in rows if r["Location_Raw"]]
    print(f"{len(rows)} families, {len(have)} with a Location -> {sum(1 for r in have if r['Town'])} towns, "
          f"{len({r['Town'] for r in have if r['Town']})} distinct (was {len({r['Location_Raw'] for r in have})}), "
          f"{sum(1 for r in have if r['Town_Flag'])} flagged; written to {OUT}")
    if write:
        cur.execute("""create table if not exists ff_family_town ("FamilyID" double precision not null, "DataVersion" text not null,
            "Location_Raw" text, "City" text, "State" text, "Town" text, "Town_Note" text, "Town_Flag" text,
            primary key ("FamilyID", "DataVersion"))""")
        cur.execute('alter table ff_family_town add column if not exists "Town_Source" text')
        cur.execute('alter table ff_family_town add column if not exists "Caption_Town" text')
        cur.execute("delete from ff_family_town")
        from psycopg2.extras import execute_values  # one round trip, not one per row
        execute_values(cur, "insert into ff_family_town (" + ", ".join(f'"{c}"' for c in cols) + ") values %s", [[r[c] for c in cols] for r in rows], page_size=1000)
        con.commit()
        cur.execute("select count(*) from ff_family_town")
        print("ff_family_town rows:", cur.fetchone()[0])
    con.close()


if __name__ == "__main__":
    main(write="--write" in sys.argv)
