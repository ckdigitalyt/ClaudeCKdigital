"""Owner's notes on the picnic video (25 Dec 2026): one picture held too long, wrong hands and toes, an empty lorry, eye blinks.
Gives each long scene its own second picture and lists new versions of the faulty ones (thumb_art k*/q*, to choose from)."""
import json
P = "tools/longform/episodes/choruibhati.json"
raw = open(P).read(); e = json.loads(raw)
L = "an old long-nosed dark green 1960s Indian goods lorry with two round headlamps and an open back with wooden plank sides"
R = "a wide shallow pale winter river with broad flat sandbanks, flat level horizon"
F = ("Eight cheerful Bengali neighbours of 1974, men in shawls and sweaters, two women in cotton saris and three children, "
     "ride standing close together in the open back, seen from the chest up above the wooden side, their faces happy")
G = "a little girl of seven with short black bobbed hair in a yellow sweater and a red skirt"
SECOND = {  # shot: (characters, picture)
 "s02b": ([], "Close view at dusk beside a river road, 1974: the round glowing headlamp and dark green bonnet of an old Indian goods lorry on the right, warm light spreading in thin mist, dry grass and a pale empty road beyond"),
 "s03b": ([], f"Grey winter dawn at a small-town street corner in Bengal, 1974, plain lime-washed one-storey houses with tiled roofs: {L} waits with its headlamps on. {F}, looking down the street for someone late"),
 "s04b": (["TUKU"], "Early morning street in a small Bengal town, 1974, seen from behind: the girl Tuku runs down the empty lane towards an old dark green goods lorry waiting far ahead, her plaits flying, pale golden light"),
 "s05b": ([], f"Wide calm view, winter morning, Bengal, 1974: a long low grey concrete dam with a row of arches across a broad blue lake, flat green land on both sides, a pale clear sky, a few white birds on the water"),
 "s06b": ([], "Evening in a small plain clubroom in a Bengal town, 1974, warm yellow light, seen from behind: ten neighbours in shawls and sweaters sit in rows on wooden benches facing a table, several with one arm raised high to vote; bare lime-washed wall in front of them"),
 "s07b": ([], f"Early sunny morning in a small Bengal town street, 1974, seen from behind and above: {L} drives away down the street. {F}, looking back; far behind on the left the open wooden door of an old brick house"),
 "s08b": ([], "Night, 1974: a plain wooden window with iron bars in a small dark Bengal bedroom, soft silver light on the sill, a hurricane lantern glowing low on a small table beside it, a folded red patchwork quilt at the edge of a wooden bed"),
 "s09b": ([], "Early misty morning in a small-town Bengal street, 1974: four neighbours, two men in shawls, a woman in a green cotton sari and a boy in a blue sweater, hurry in a line towards the wooden tailboard of an old dark green goods lorry, each hugging a cloth bundle against the chest, amused faces"),
 "s12b": ([], f"Early morning beside {R}, 1974: the dark green bonnet of an old Indian goods lorry stands propped wide open, a curl of white steam rising from the engine; six neighbours in shawls and sweaters stand in a half circle a few steps away watching with worried faces, their arms wrapped in their shawls"),
 "s13b": (["TUKU"], "Close portrait on a misty river road, 1974: the girl Tuku looks up sideways with narrowed curious eyes and closed lips, as if she has noticed something; behind her, blurred, the dark green side of an old lorry"),
 "s14b": ([], f"Winter morning on pale river sand, 1974: a group of eight picnic people of a small Bengal town, men in shawls, women in cotton saris, children in sweaters, stand and sit about disappointed beside baskets and big black cooking pots, {R} behind them, an old dark green lorry on the road above"),
 "s15b": ([], f"Sunny morning on pale river sand, 1974: eight picnic people of a small Bengal town, men in shawls and sweaters, women in cotton saris and two children, burst into happy laughter together, seen from the chest up, close together, {R} behind them"),
 "s17b": ([], "Sunny river bank, 1974: the tall schoolmaster with black-rimmed glasses and a thick black moustache, in a white panjabi and a brown sleeveless sweater, stands with a grave face, his hands behind his back; next to him a lanky youth with a big mop of black hair in a mustard yellow sweater listens, his hands in his pockets"),
 "s18b": (["NONTU"], "Sunny earth road under green trees, Bengal, 1974, wide view: the youth Nontu runs along the road away from the river, dust at his heels, his yellow sweater bright in the sun"),
 "s19b": ([], f"Sunny river road, 1974, wide view: {L} stands at the side of the road with its bonnet open, a cycle-rickshaw with a black folding hood parked behind it, {R} below"),
 "s20b": (["TUKU"], f"Sunny pale river sand, 1974, seen from behind: the girl Tuku stands looking at one empty old cane armchair with a round woven back placed on the sand facing {R}"),
 "s21b": ([], "Sunny sandy river bank, Bengal, 1974, wide view: two boys in sweaters play badminton, one leaping with his racket raised; to the side three children crouch round a small neat stack of flat stones, playing; green trees and a wide pale river behind"),
 "s22b": ([], "Sunny river bank, 1974: a jolly bald Bengali cook of fifty in a white sleeveless vest, a red-checked cotton cloth over one shoulder, sits on a low wooden stool behind a very big round blackened cooking pot steaming on red bricks, frowning playfully at a lanky youth with a mop of black hair in a mustard yellow sweater who leans over to smell the steam with his eyes closed"),
 "s23b": ([], f"Low view over pale rippled river sand, winter 1974: a line of small bare footprints of two people walking side by side leads down to {R}, sparkling morning light on the water"),
 "s24b": (["THAKUMA", "TUKU"], f"Winter morning, 1974, side view from a little distance: the old woman Thakuma and the girl Tuku stand side by side ankle-deep in the clear shallow water of {R}; Thakuma's face is lifted to the sun with closed eyes, her shawl wrapped round both arms; Tuku looks up at her"),
 "s25b": ([], f"Winter morning, Bengal, 1974, wide quiet view: {R}, soft golden light on the ripples, two white egrets standing in the shallows, a narrow wooden country boat resting on the sand"),
 "s26b": ([], "Winter noon on pale river sand, Bengal, 1974: a long row of eight neighbours in sweaters and shawls, men, women and children, sit cross-legged on mats, each before a round leaf plate heaped with white rice and red-brown curry, heads bent, eating hungrily with the right hand"),
 "s27b": ([], "Close still life, winter noon on river sand, Bengal, 1974: one small shiny brass pot of steaming yellow khichuri standing apart on a clean low wooden stool, a round green leaf plate beside it; far behind, blurred, a very big black pot on red bricks"),
 "s28b": (["SUDHIR"], "Close portrait in warm winter sunlight on a river bank, 1974: the tall man Sudhir, his stern face gone soft, looks down with moist eyes and a small closed-lip smile, the shining river behind him"),
 "s29b": ([], "Golden late afternoon on an earth road along a river, 1974, seen from behind: a cycle-rickshaw with a black folding hood rolls away under green trees, a small grey-haired woman in a white sari sitting inside, long soft shadows on the road"),
 "s30b": ([], f"Nightfall on a river road, 1974, deep blue mist: {L}, both headlamps shining. {F} in the lamplight, cheering"),
 "s32b": ([], f"Bright sunny winter morning, 1975: {L} has stopped beside {R}. {F}, all laughing, two boys already on the ground running towards the sand"),
 "s33b": ([], "Sunny morning, 1999, on a road above a wide pale river in Bengal: an old blue and yellow country bus with a rounded front stands at a small roadside tea stall with bamboo posts and a thatched roof, a few passengers in shawls beside it"),
 "s34b": ([], "Close still life, 1999, roadside tea stall in Bengal: the soot-black underside of a big old round cooking pot leaning against a mud oven, soft black soot on the clay beside it, a red and white checked cotton cloth hanging next to it, morning light"),
 "s35b": ([], "Night, 1974, small-town Bengal lane in deep blue darkness: a tall thin man in a white dhoti and a brown shawl, seen from behind, walks alone towards the lit window of a small tiled house, one hurricane lantern glowing at his side, a dark lorry parked by the wall"),
 "s36b": ([], "Night inside an old Bengal house, 1974: a half-open wooden door between two rooms; through the gap, in warm lantern light, a small grey-haired grandmother in a white sari and a little girl with two plaits sit in bed under a red quilt, talking; the near room is dark"),
 "s37b": ([], "Winter dawn, 1974: the long empty verandah of an old brick house in a small Bengal town, red cement floor, one bare spot by the wall where a chair has always stood, four faint round marks on the floor there, soft first light"),
 "s38b": ([], "Close view, golden winter light, 1999: two pairs of bare feet, a grown woman's and a small child's, seen from behind up to the ankles in clear shallow river water, the green cotton hem of a sari just above the ripples"),
 "s39b": ([], f"Golden evening on a river bank, Bengal, 1974, wide view from behind: ten picnic people of all ages in shawls and sweaters sit close together in a half circle round a small fire on the sand, {R} shining under an orange sky"),
}
FIX = {
 "k07": ([], "Early sunny morning, 1974: a small grandmother of sixty-five, grey hair in a neat bun, in a plain all-white cotton sari and an ash-grey woollen shawl, stands in the open wooden doorway of an old brick house in a small Bengal town, seen from the waist up; her right hand is raised beside her shoulder in a small wave, her left arm wrapped inside the shawl; a gentle closed-lip smile; the long empty verandah behind her"),
 "k10": ([], f"Early misty morning, 1974: {L} drives along a dusty red-earth road beside a wide pale river, dust rising behind its wheels. {F}, singing, a driver at the wheel"),
 "k11": ([], f"Early morning beside {R}, in the level red-earth country of Birbhum, Bengal, 1974, wide view: {L} has stopped at the side of an earth road high on the bank. {F} but puzzled now, looking towards the bonnet; far away across the water the long low line of a river barrage in the mist"),
 "k12": (["ANWAR"], "Close view from the waist up beside a misty river: the lorry driver Anwar faces us, both hands raised open at the height of his shoulders, wide apart, palms towards us, five separate fingers on each hand, palms smeared with black soot, a helpless look on his round clean-shaven face; behind him the round headlamp and radiator grille of an old dark green lorry"),
 "k15": ([], "On a sunny sandy river bank, 1974, seen from the waist up: a jolly bald Bengali cook of fifty in a white sleeveless vest, a red-checked cotton cloth over one shoulder, stands with both arms folded across his chest, his hands tucked under his arms, smiling warmly; in front of him the wide rim of a very big empty blackened cooking pot with a long iron ladle standing in it"),
 "k21": (["THAKUMA"], "The old woman Thakuma sits in a cane armchair on a sunny sandy river bank, 1974, both hands resting in her lap under her grey shawl, smiling softly, looking down at one small white badminton shuttlecock that lies on her lap"),
 "k23": (["THAKUMA", "TUKU"], "Seen from behind on wide pale sand, soft winter light, 1974: the grandmother Thakuma, wrapped in her grey shawl from shoulders to elbows, walks barefoot slowly towards the shining shallow river, her bare arm round the shoulders of the girl Tuku who walks close beside her"),
 "k24": ([], "View from behind and above in clear shallow river water over rippled golden sand, 1974: an old woman's two bare brown heels and ankles, side by side, the plain white hem of her cotton sari lifted just above the water, small bright ripples round her ankles, winter sun"),
 "k27": (["SUDHIR", "THAKUMA"], "Winter noon on a sunny river bank, 1974: the tall man Sudhir, in his long-sleeved white panjabi and brown sleeveless sweater with a red-checked cotton cloth tied round his waist, bends forward and with a ladle in his right hand serves yellow khichuri onto a leaf plate on a low wooden stool; the grandmother Thakuma sits in a cane armchair on the right, her arms and hands wrapped in her grey shawl, looking up at him with shining eyes"),
 "k28": (["THAKUMA"], "Close portrait in warm sunlight on a sandy river bank, 1974: the old woman Thakuma, in her white sari, the grey shawl covering her arms, sits in a cane armchair, smiling warmly with closed lips, looking up; on a low wooden stool in front of her a round green leaf plate of soft yellow khichuri; the shining river behind her"),
 "k36": (["SUDHIR"], "Night in an empty plain clubroom, 1974: the tall man Sudhir sits alone on a long wooden bench, wrapped in a brown shawl that covers his arms and hands, looking down in thought, his face clearly lit by one bright hurricane lantern on the table beside him"),
 "k37": (["THAKUMA"], "Winter dawn, 1974: the grandmother Thakuma, dressed for an outing, sits waiting on the edge of the long empty verandah of an old brick house, her arms and hands inside her grey shawl, a round tin box beside her on the floor, a secret closed-lip smile, first golden light on her face"),
}
row = lambda i, c, p: dict(id=i, p=p, thumb=False, size=[1536, 1024], **({"chars": c} if c else {}))
B = ". Calm, simple composition"
extra = [row(k + x, c, p + ("" if x == "a" else B if x == "b" else ". Seen from slightly further back")) for k, (c, p) in FIX.items() for x in "abc"]
extra += [row("q" + k[1:3], c, p + B) for k, (c, p) in SECOND.items()]
moves = ["push", "pan_left", "pull", "pan_right"]
done = set()
for s in e["scenes"]:
    for h in s["shots"]:
        if h["id"] in SECOND:
            c, p = SECOND[h["id"]]
            for k in ("reuse", "zoom", "cy", "crop_fy"): h.pop(k, None)
            h.update(p=p, focus=[0.5, 0.45], move=moves[s["id"] % 4]); done.add(h["id"])
            if c: h["chars"] = c
    n = s["shots"][-1]["id"] + "b"
    if len(s["shots"]) == 1 and n in SECOND:
        c, p = SECOND[n]
        s["shots"].append(dict(id=n, p=p, focus=[0.5, 0.45], move="pan_right", **({"chars": c} if c else {}))); done.add(n)
assert done == set(SECOND), set(SECOND) - done
e["thumb_art"] = [t for t in e.get("thumb_art", []) if t["id"][0] not in "kq"] + extra
open(P, "w").write(json.dumps(e, ensure_ascii=False, indent=1 if raw.startswith('{\n "') else None))
print(len(SECOND), "second pictures;", len(extra), "extra versions; paint:")
print(",".join(sorted(SECOND) + [t["id"] for t in extra]))
