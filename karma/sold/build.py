"""Build the Karma Tales spec for "SOLD" from the screenplay.

Dialogue lines become character lines (performance notes become ElevenLabs audio tags);
stage directions are read by the narrator so the story works by ear. Every scene gets its own
picture: the ten supplied frames where they belong, the rest drawn with the cast as references.
Run: python karma/sold/build.py -> karma/sold/episode.json
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
SRC = (HERE / "script.txt").read_text()

ROLE = {"BUYER / MARA": "MARA", "AARON, PHONE": "AARON"}
VOICES = {
    "NARRATOR": "Brian", "HELEN": "id:XHyGEEXDSpWQ3Yc8VlsJ",
    "CLAIRE": "Sarah", "NATE": "Eric", "MARA": "Matilda", "DOT": "Matilda", "LUIS": "Roger", "JO": "Laura",
    "AARON": "Will", "ELLA": "Laura", "YOUNG BUYER": "Will", "WOMAN": "Sarah", "MAN": "Bill", "ARMCHAIR BUYER": "Laura",
}
VOICE_FILE = HERE / "voices.json"  # designed voices, once created, override the defaults above
if VOICE_FILE.exists():
    VOICES.update(json.loads(VOICE_FILE.read_text()))

PLACE = {  # section -> setting
    "hall": "the burgundy-walled living room and front hall of Helen's modest American house, oak trim, estate-sale price tags on furniture, daytime",
    "kitchen": "Helen's modest cream kitchen with an oak pantry door, half-empty counters, daytime",
    "porch": "the front porch in steady rain, water sheeting off a leaking gutter, grey afternoon light",
    "stairs": "the front hall stairs and the open front door with a moving truck in the driveway, daytime",
    "dining": "the dining table in the burgundy living room, warm lamp light, late afternoon",
    "dusk": "Helen's cream kitchen at dusk, warm window light, the oak pantry door",
}
SECTION_PLACE = {1: "hall", 2: "hall", 3: "hall", 4: "kitchen", 5: "kitchen", 6: "hall", 7: "hall", 8: "hall", 9: "hall",
                 10: "stairs", 11: "hall", 12: "porch", 13: "kitchen", 14: "kitchen", 15: "kitchen", 16: "kitchen",
                 17: "dining", 18: "hall", 19: "hall", 20: "hall", 21: "hall", 22: "hall", 23: "kitchen", 24: "dusk"}
CAST = {n: f"karma/cast/sold/{n}.jpg" for n in ("helen", "claire", "nate", "mara", "dot", "luis", "jo", "aaron", "ella")}
P = "Photorealistic 35mm film portrait, head and shoulders, soft natural window light, plain muted background, present day, "
PORTRAITS = {
    "mara": P + "a 55-year-old American woman with short sandy-grey hair, small visible hearing aids, reading glasses on a cord, blue cardigan, blunt curious expression.",
    "dot": P + "a 65-year-old American woman, soft white curls, round kind face, pink cheeks, floral blouse under a quilted vest, embarrassed gentle eyes.",
    "luis": P + "a 46-year-old Mexican-American man, short black hair greying at the temples, trimmed moustache, navy moving-company polo shirt, practical polite face.",
    "jo": P + "a 54-year-old American woman, straight dark bob with grey streaks, charcoal blazer over a black turtleneck, firm untheatrical expression.",
    "aaron": P + "a 38-year-old American man, baseball cap, short brown beard, grey hoodie, friendly honest face.",
    "ella": P + "a 10-year-old American girl, light brown hair in two braids, freckles, yellow raincoat, serious curious eyes.",
}
LOOKS = {
    "helen": "Helen (the 61-year-old woman from her reference photo: wavy grey bob, plum hooded jacket, cream sweater, turquoise ring)",
    "claire": "Claire (the 37-year-old woman from her reference photo: auburn shoulder-length hair, dark green blouse)",
    "nate": "Nate (the 41-year-old man from his reference photo: dark curly hair, beard, rust canvas jacket, navy shirt)",
    "mara": "Mara (the woman from her reference photo: short sandy-grey hair, blue cardigan)",
    "dot": "Dot (the elderly woman from her reference photo: white curls, quilted vest)",
    "luis": "Luis (the man from his reference photo: navy moving-company polo)",
    "jo": "Jo (the woman from her reference photo: dark bob, charcoal blazer)",
    "aaron": "Aaron (the man from his reference photo: baseball cap, grey hoodie)",
    "ella": "Ella (the girl from her reference photo: braids, yellow raincoat)",
}
STYLE = ("Photorealistic still from a prestige American family drama film, shot on 35mm, warm cinematic lighting, "
         "shallow depth of field, natural skin texture, wide 16:9 frame. Keep every person's face, hair and clothes exactly "
         "consistent with their reference photo. No text, no captions, no readable writing, no watermark. ")
SHOTS = ["Medium two-shot", "Close-up", "Wide shot", "Over-the-shoulder shot", "Medium shot", "Detail insert shot with faces partly visible"]
FRAME_FOR_SECTION = {1: "01", 2: "02", 4: "03", 6: "04", 8: "05", 12: "06", 13: "07", 15: "08", 21: "09", 24: "10"}
STAGE_ONLY = re.compile(r"\b(Title|Fade out|Hold on the small pencil mark|Hold|Two beats|A beat|A pause)\.\s*")


def tags(note):
    return f"[{note.strip()}] " if note else ""


def parse():
    sections, cur = [], None
    for raw in SRC.splitlines():
        line = raw.strip()
        m = re.match(r"^(\d\d) \| ([^|]+)\|", line)
        if m:
            cur = {"n": int(m.group(1)), "name": m.group(2).strip(), "lines": []}
            sections.append(cur)
            continue
        if cur is None or not line or line == "END.":
            continue
        if line.startswith("[") and line.endswith("]"):
            text = STAGE_ONLY.sub("", line[1:-1]).strip()
            if text:
                cur["lines"].append(["NARRATOR", text, "cue"])
            continue
        m = re.match(r"^([A-Z][A-Z ,/]+?)(?: \(([^)]*)\))?: (.+)$", line)
        if m:
            who = ROLE.get(m.group(1).strip(), m.group(1).strip())
            cur["lines"].append([who, tags(m.group(2)) + m.group(3).strip(), "line"])
    return sections


def chunks(sec):
    if sec["n"] == 1:  # the hook: one short scene per line so the opening moves
        return [[x] for x in sec["lines"]]
    out, cur, size = [], [], 0
    for x in sec["lines"]:
        if cur and (size + len(x[1]) > 650 or (x[2] == "cue" and size > 380)):
            out.append(cur)
            cur, size = [], 0
        cur.append(x)
        size += len(x[1])
    if cur:
        out.append(cur)
    return out


def who_in(chunk):
    names = []
    for role, text, kind in chunk:
        cand = [role.lower()] if role != "NARRATOR" else []
        cand += [n for n in CAST if re.search(rf"\b{n.title()}\b", text)]
        for c in cand:
            if c in CAST and c not in names:
                names.append(c)
    return names[:3] or ["helen"]


def moment(chunk):
    cue = next((t for r, t, k in chunk if k == "cue"), None)
    if cue:
        return cue.split(". ")[0].rstrip(".")
    role, text, _ = chunk[0]
    return f"{role.title()} speaks, " + ("emotional and intimate" if "[" in text else "tense and quiet")


def main():
    scenes, n = [], 0
    for sec in parse():
        for k, ch in enumerate(chunks(sec)):
            n += 1
            sid = f"t{n:03d}"
            people = who_in(ch)
            s = {"id": sid, "lines": [[r, t] for r, t, _ in ch], "chars": people, "place": "", "sec": sec["n"]}
            frame = FRAME_FOR_SECTION.get(sec["n"])
            if k == 0 and frame:
                s["file"] = f"karma/sold/frames/{frame}.jpg"
                s["image"] = ""
            else:
                s["image"] = (f"{SHOTS[n % len(SHOTS)]} in {PLACE[SECTION_PLACE[sec['n']]]}. "
                              f"Moment: {moment(ch)}. Restrained, realistic emotion.")
            if k == 0 and sec["n"] > 1:
                s["cut"] = True
            scenes.append(s)
    # The hook: the first two moments move (5-second clips), everything after is still pictures.
    scenes[0]["file"], scenes[0]["image"] = "karma/sold/frames/05.jpg", ""
    scenes[0]["motion"] = "Slow push in on Helen's face as she stares at her own framed memorial portrait with a black ribbon, her hand tightening on the frame"
    scenes[0]["motion_seconds"] = 5
    scenes[1]["file"], scenes[1]["image"] = "karma/sold/frames/01.jpg", ""
    scenes[1]["motion"] = "Slow push in from the doorway as Helen stops with her suitcase, the buyer in the blue cardigan turns with the sweater, the memorial photo with black ribbon in the background"
    scenes[1]["motion_seconds"] = 5
    for s in scenes[2:4]:
        s.pop("file", None)
    scenes[1]["sfx"] = [["Keys in a front door lock, the door swings open, a small shop bell rings inside a quiet house", 3.0, 0.35, "start"]]

    by_sec = {}
    for s in scenes:
        by_sec.setdefault(s["sec"], s["id"])
    music = [[by_sec[x], m] for x, m in ((1, "tension"), (4, "wonder"), (8, "tension"), (12, "wonder"), (15, "tension"),
                                         (17, "wonder"), (19, "tension"), (21, "wonder"), (24, "wonder"))]
    ambiences = {
        "house": ["Quiet suburban house interior during an estate sale, distant murmurs, floorboards, a clock ticking softly", 0.06],
        "rain": ["Steady rain off a leaking gutter onto a wooden porch, quiet street", 0.08],
        "kitchen": ["Quiet kitchen room tone, refrigerator hum, a clock ticking", 0.05],
    }
    ambience = [[by_sec[1], "house"], [by_sec[4], "kitchen"], [by_sec[6], "house"], [by_sec[12], "rain"], [by_sec[13], "kitchen"],
                [by_sec[17], "house"], [by_sec[23], "kitchen"]]
    title = "She Came Home From Vacation to Find Her Own Funeral Sale"
    sid = lambda sec, off=0: scenes[[s["id"] for s in scenes].index(by_sec[sec]) + off]["id"]
    shorts = [
        ("short1", sid(1), sid(3, 1), "SHE CAME HOME|TO HER OWN FUNERAL", "She Came Home Early and Found Her Own Funeral Sale #shorts"),
        ("short2", sid(5), sid(5, 1), "WHO IS WEARING|MY FATHER'S WATCH?", "Her Daughter Sold Her Father's Watch. She Was Still Alive. #shorts"),
        ("short3", sid(12), sid(12, 1), "HER SON THOUGHT|SHE WAS DEAD", "Her Son Grieved Her for 4 Days. Then She Opened the Door. #shorts"),
        ("short4", sid(17), sid(17, 1), "THE LITTLE GIRL|AND THE WATCH", "A Little Girl Bought Her Father's Watch for $11. Then Helen Told Her Its Story. #shorts"),
        ("short5", sid(19), sid(19, 1), "\"HELEN MERCER|IS ALIVE\"", "She Made Her Daughter Post the Truth in Front of Everyone #shorts"),
    ]
    for s in scenes:
        s.pop("sec")
    spec = {
        "title": "Karma Tales - SOLD", "voices": VOICES, "cast": CAST, "portraits": PORTRAITS, "looks": LOOKS, "style": STYLE,
        "resolution": "2K", "music": music, "places": {}, "ambiences": ambiences, "ambience": ambience, "tail": 3.0,
        "captions": False, "scenes": scenes, "thumbnail_file": "karma/sold/thumb.jpg",
        "youtube": {
            "title": title, "category": "24", "long_url": "https://youtu.be/duK4YeoCmKE", "long_label": "🎬 Full story",
            "description": ("Helen Mercer came home from a ten-day trip and walked into an estate sale. Strangers were buying her bed, "
                            "her kettle, her father's watch. Next to the coffee sat her own photograph, wrapped in a black ribbon.\n\n"
                            "Her daughter had told everyone she was dead. Her son had believed it.\n\n"
                            "Karma Tales: stories where the truth always finds its way home.\n\n"
                            "This story is fiction. Any resemblance to real people or events is coincidental. Narration and images are AI-generated.\n\n"
                            "#karmatales #familydrama #audiodrama #familysecrets"),
            "tags": ["karma tales", "family drama", "audio drama", "estate sale", "mother and daughter", "family secrets",
                     "betrayal story", "story for adults", "drama story", "karma story"],
            "shorts_description": f"Full story on Karma Tales: {title}\n\n#shorts #karmatales #familydrama",
        },
        "shorts": [{"id": i, "from": a, "to": b, "title": t, "youtube_title": y} for i, a, b, t, y in shorts],
    }
    (HERE / "episode.json").write_text(json.dumps(spec, indent=1))
    chars = sum(len(t) for s in scenes for _, t in s["lines"])
    print(f"{len(scenes)} scenes, {sum(1 for s in scenes if s.get('file'))} supplied frames, {chars} characters "
          f"(~{chars / 15 / 60:.0f} min)")


if __name__ == "__main__":
    main()
