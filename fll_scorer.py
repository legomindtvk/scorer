#!/usr/bin/env python3
"""Robotimängu punktitabel FIRST LEGO League Challenge BIOGLOW (2026-27) jaoks.

Mitteametlik harjutusvahend. Lõplik sõna on reegliraamatul ja kohtunikul.
Käivita:  python fll_scorer.py
"""

YN = ("ei", "jah")
NE = " [ükski varustus ei puuduta mudelit]"
TOKEN_POINTS = (0, 10, 15, 25, 35, 50, 50)  # indeksiks on järelejäänud žetoonide arv
DOCKS = ("kaevandus", "linn", "talu")
DOCK_GOAL = {"kaevandus": "canopy", "linn": "skylight", "talu": "compost"}


def q(key, text, choices=YN, when=None):
    """Küsimus. choices: sõnade ennik (tuple) või täisarv vahemiku 0..N jaoks."""
    return (key, text, choices, when)


SECTIONS = [
    ("EI", "Varustuse kontroll", [
        q("inspect", "Kas kõik mahub ühte stardiallasse, maksimaalselt 305 mm kõrge?")]),
    ("M01", "Droonivaatlus" + NE, [
        q("drone", "Kas droon ei puuduta enam matti?"),
        q("lidar", "Kas LiDAR-kaart on täielikult ümber pööratud ja skaneerimismarker vähemalt osaliselt uuringualas?",
          when=lambda a: a["drone"])]),
    ("M02", "Plahvatavad seemned", [
        q("seeds", "Seemned, mis ei puuduta enam vart", 3)]),
    ("M03", "Pööra kivi ümber", [
        q("flag", "Kas uurimislipp on alla lastud?"),
        q("rock", "Kas kivi on tagastatud oma algasendisse?", when=lambda a: a["flag"])]),
    ("M04", "Õnnelikud lehed" + NE, [
        q("habitat", "Kas ritsikas on lõpus vähemalt osaliselt leheelupaigas?"),
        q("leaves", "Eemaldatud lehed, mis ei puuduta enam pesa", 2,
          when=lambda a: a["habitat"]),
        q("katydid", "Kas ritsikas algasendis ja elupaigas on omavahel kooskõlas?",
          when=lambda a: a["leaves"] == 2)]),
    ("M05", "Sirutuvad juured" + NE, [
        q("root", "Juur on välja sirutatud", ("ei", "osaliselt", "täielikult"))]),
    ("M06", "Lehelõikajate möll", [
        q("ant", "Kas sipelgas puudutab pesa?"),
        q("fragments", "Lehetükid pesa sees", 4, when=lambda a: a["ant"])]),
    ("M07", "Hiiglaslik seen" + NE, [
        q("mycelium", "Kas seeneniidistik on täielikult välja sirutatud?"),
        q("links", "Ühendused vastasmeeskonna täielikult välja sirutatud juurega (0, kui puudub/kaugmäng)", 2,
          when=lambda a: a["mycelium"])]),
    ("M08", "Sassis", [q("vine", "Kas väät puudutab matti?")]),
    ("M09", "Uurimisplatvorm" + NE, [
        q("platform", "Kas uurimisplatvorm on üles tõstetud?"),
        q("camera", "Kas rajakaamera on paigaldatud?"),
        q("treeseed", "Kas seeme ei puuduta enam puud?")]),
    ("M10", "Õrnad mikroelupaigad" + NE, [
        q("spider", "Kas ämbliku elupaik on algasendis?"),
        q("snail", "Kas teo elupaik on algasendis?")]),
    ("M11", "Aken minevikku", [q("cover", "Kas juurekate on alla lastud ja puudutab matti?")]),
    ("M12", "Metsa vanem" + NE, [
        q("cane", "Kas kepp on täielikult üles tõstetud ja puudutab puud?"),
        q("tie", "Kas tugiside on ümber posti?")]),
    ("M13", "Tugiliik", [
        q("keystone", "Kas sinu liik on taastamisplatvormil ja noored puud on üles tõstetud?")]),
    ("M14", "Uuenemise seemned", [
        q("station", "Seemned ümberistutusjaamas", 4),
        q("station_mat", "Kui paljud neist puudutavad ka matti", 4,
          when=lambda a: a["station"] > 0)]),
    ("M15", "Biotsentriline arhitektuur" + NE, [
        q("dock", "Millises dokis mudel asub", DOCKS),
        q("canopy", "Kas pesavõra on üles tõstetud?"),
        q("skylight", "Kas aiakatuseaken on täielikult sees?"),
        q("compost", "Kas kompostiluuk on täielikult avatud ja puudutab matti?")]),
    ("PT", "Täpsusžetoonid", [q("tokens", "Allesjäänud žetoonid", 6)]),
]


def score(a):
    """Tagastab {sektsiooni id: punktid}. Puuduvad vastused loetakse nulliks/ei-ks."""
    g = lambda key: int(a.get(key, 0))
    drone, flag, habitat = g("drone"), g("flag"), g("habitat")
    leaves = g("leaves") if habitat else 0
    goal = DOCK_GOAL[DOCKS[g("dock")]] if a.get("dock") is not None else None
    mycelium = g("mycelium")
    station = g("station")
    return {
        "EI": 20 * g("inspect"),
        "M01": drone * (20 + 10 * g("lidar")),
        "M02": 10 * g("seeds"),
        "M03": flag * (20 + 10 * g("rock")),
        "M04": (10 if leaves else 0) + (20 if leaves == 2 and g("katydid") else 0),
        "M05": (0, 10, 20)[g("root")],
        "M06": 10 * g("fragments") * g("ant"),
        "M07": mycelium * (20 + 10 * g("links")),
        "M08": 30 * g("vine"),
        "M09": 10 * (g("platform") + g("camera") + g("treeseed")),
        "M10": 10 * (g("spider") + g("snail")),
        "M11": 20 * g("cover"),
        "M12": 20 * g("cane") + 10 * g("tie"),
        "M13": 30 * g("keystone"),
        "M14": 5 * station + 5 * min(g("station_mat"), station),
        "M15": 10 * (g("canopy") + g("skylight") + g("compost") + g(goal)),
        "PT": TOKEN_POINTS[g("tokens")],
    }


def ask(text, choices):
    """Küsib kuni sobiva vastuseni. Tagastab arvu või valitud sõna indeksi."""
    if isinstance(choices, int):
        hint = f"0-{choices}"
    else:
        hint = "/".join(choices)
    while True:
        reply = input(f"  {text} [{hint}]: ").strip().lower()
        if isinstance(choices, int):
            if reply.isdecimal() and int(reply) <= choices:
                return int(reply)
        elif reply:
            matches = [i for i, c in enumerate(choices) if c.startswith(reply)]
            if len(matches) == 1:
                return matches[0]
        print(f"    Palun vasta {hint}.")


def run_section(section, answers):
    sid, name, questions = section
    print(f"\n{sid}  {name}")
    for key, _, _, _ in questions:
        answers.pop(key, None)
    for key, text, choices, when in questions:
        answers[key] = ask(text, choices) if not when or when(answers) else 0


def report(answers):
    points = score(answers)
    print("\n" + "=" * 44)
    for sid, name, _ in SECTIONS:
        print(f"{sid:<4} {name.replace(NE, ''):<28}{points[sid]:>6}")
    print("-" * 44)
    print(f"{'KOKKU':<33}{sum(points.values()):>6}")


def main():
    ids = {s[0]: s for s in SECTIONS}
    while True:
        print("\nFLL BIOGLOW punktitabel. jah/ei jaoks piisab j/e.")
        answers = {}
        for section in SECTIONS:
            run_section(section, answers)
        while True:
            report(answers)
            cmd = input("\nParanda sektsiooni (nt M04), 'uus' mäng või 'q' väljumiseks: ").strip().upper()
            if cmd == "Q":
                return
            if cmd == "UUS":
                break
            if cmd.startswith("M") and cmd[1:].isdecimal():
                cmd = f"M{int(cmd[1:]):02d}"
            if cmd in ids:
                run_section(ids[cmd], answers)
            else:
                print("Tundmatu sektsioon.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()