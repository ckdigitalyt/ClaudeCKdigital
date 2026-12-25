"""First-train video: a second, different picture for every long scene (owner, 25 Dec 2026: no picture held long)."""
import json
P = "tools/longform/episodes/prothom_rail.json"
e = json.load(open(P))
ENG = "a small dark green 1850s steam engine with a very tall thin black chimney, a round polished brass dome and large spoked iron wheels"
CAR = "small dark red wooden railway carriages like horse coaches on iron wheels"
B = {
1: ([], "Close view of a rough grey sea after a storm, 1854: one painted wooden carriage door floats among white foam and broken planks, low clouds, first pale light"),
2: ([], f"Seen from the side in golden evening light, Bengal, 1854: {ENG} pulling three {CAR} crosses flat green rice fields, a long white trail of steam behind it"),
3: ([], "Inside a wooden railway carriage as a frightened boy imagines it, 1873: empty plain wooden benches tilted at a steep angle, two cloth bundles and one round cap flying through the air, bright window"),
4: (['RABI'], "Close portrait, 1873, soft daylight: the boy Rabi looks up with large serious eyes and closed lips, a little worried, blurred old Calcutta verandah behind"),
5: ([], "Morning on the wide calm Hooghly river, Bengal, 1850s: a wooden country boat with a round cane roof glides along, one boatman standing at the stern oar, flat green bank with coconut palms"),
6: ([], "Close view, 1854: an open iron firebox glowing with bright orange coals in the dark front of a steam boiler, a round glass water gauge beside it, white steam curling"),
7: ([], "A finished railway line in flat green Bengal, 1854, wide empty view: shining rails end at a small new red brick platform with nobody on it, one brown cow grazing beside the track"),
8: ([], "A big three-masted wooden sailing ship under full white sails on a wide blue ocean, 1854, bright sun, long waves, seen from the side"),
9: ([], "Seen from behind on a brick river landing in Calcutta, 1854: a small crowd of men in white dhotis and shawls stands looking out over the wide empty river under a big pale sky"),
10: ([], "Close still life on a wooden desk in Calcutta, 1854: a large sheet of blank cream paper, a brass compass, a wooden ruler, a burnt-down candle and an empty wooden model stand"),
11: ([], "Morning in front of an open workshop in old Calcutta, 1854: three elegant black horse carriages with big thin wheels stand in a row, one brown horse tied beside them"),
12: ([], "In an open workshop in Calcutta, 1854, bright daylight: one new small wooden railway carriage, freshly painted dark red, stands finished on iron wheels, pots of red paint and wood shavings on the floor"),
13: ([], f"Low front view on a single railway track, Bengal, June 1854: {ENG} comes straight towards us with white steam on both sides, dark monsoon clouds behind"),
14: ([], "The edge of a Bengal village of thatched huts, June 1854: two white bullocks stand panting under a mango tree with mud on their legs, looking back the way they came, two surprised village children beside them"),
15: ([], "Wide view from behind of a big crowd of men in white dhotis and coloured shawls in front of the closed wooden door of an old pillared office building in Calcutta, 1854, sunny day"),
16: ([], "The wide calm Hooghly river, 1854, golden morning: in the middle a white paddle steamer with one tall black chimney crosses with passengers in white on its deck, far bank flat and green with a few white houses"),
17: ([], "Evening in an old Calcutta room, 1860s: a Bengali writer of twenty-five with a thin moustache, in a white tunic and shawl, sits writing by an oil lamp, an amused smile on his face"),
19: ([], "Seen from behind, 1860s: a tight crowd of men in white dhotis and coloured shawls presses towards one small square ticket window in a plank wall at a river landing, bright morning"),
20: ([], "A small wooden country ferry full of passengers in white wraps on the wide sunny river, 1860s, a very fat man in a saffron wrap and a very thin tall man in a brown wrap sitting among them, relieved smiles"),
21: ([], f"Close side view in golden morning light, 1854: a row of three {CAR} stands at a low platform, their little doors open, a few passengers in white dhotis and shawls waiting beside them"),
22: ([], "Inside a fine 1850s first-class railway carriage: soft dark blue padded seats, polished wood, small curtained windows, sunlight; empty and elegant"),
23: ([], f"Wide view of a very small new railway station in Bengal, 1854: {ENG} pulls four {CAR} slowly away from the low platform in white steam; a crowd in white clothes stands watching, seen from behind"),
24: ([], "A big old mango tree beside a railway line in Bengal, 1854: five village boys in short dhotis sit along its thick branches, looking down to the left with mouths open in wonder"),
26: ([], "Inside a modern Indian suburban electric train today, sunny: a row of passengers sits by the windows, a woman in a yellow sari and a student with a backpack, green fields outside"),
27: ([], "Bengal, 1853: five men of different kinds stand apart on a village road, a priest in white, a fisherman with a net on his shoulder, a merchant in a red shawl, a farmer and a Muslim teacher with a white cap, each looking a different way"),
28: ([], "Close view along an open-sided wooden railway wagon, 1854: eight smiling Bengali passengers in white wraps and coloured shawls, old and young, sit shoulder to shoulder with bundles on their laps, morning sun on their faces"),
29: ([], "View from the open side of a moving wooden railway wagon, Bengal, 1854: bright green rice fields, a village pond with white egrets and rows of palms under a wide sky, the plain wooden edge of the wagon in front"),
30: ([], "A large white feast tent in winter sunshine, Bardhaman, 1855: long tables with white cloths, brass plates and marigold garlands, guests in shawls and black coats sitting far down the tables"),
31: ([], f"Night on a railway line in Bengal, 1850s: {ENG} pulls two dark red mail carriages through the darkness, its round front lamp shining, white steam lit gold"),
32: ([], "Afternoon on a mud veranda in Bengal, 1880s: an old woman in a white cotton sari sits bent over a large white kantha quilt spread on her lap, sewing with a red thread, soft sunlight"),
33: ([], "Evening at the door of a poor old brick house in a Bengal village, 1910s: a thin girl of eleven in a faded sari tells a tall story with wide innocent eyes, her small brother of six beside her in a white dhoti looks at the ground, their arms at their sides"),
34: (['RABI'], "Seen from the side on a low railway platform, 1873: the boy Rabi in his velvet cap stands very still, looking down anxiously at the narrow wooden step of a dark red railway carriage"),
36: ([], "Wide calm view, 1873: a steam train of five small dark red wooden carriages rolls smoothly through a quiet flat green country, a soft line of white steam, everything peaceful"),
37: (['RABI'], "Close portrait from outside the open window of a wooden railway carriage, 1873: the boy Rabi looks out with shining eyes and a wide happy smile, wind in his face, green reflections on the wood"),
38: ([], "Today: the great red brick Howrah station with its tall square towers in warm morning light, yellow taxis and people in front, seen from far away"),
39: ([], "Today, golden light: a small country railway platform in Bengal, one empty bench under a big banyan tree, two old suitcases standing beside it, rails running into the distance"),
}
seen = set()
for s in e["scenes"]:
    n = s["id"] + 1
    if n not in B: continue
    c, p = B[n]
    h = s["shots"][-1]
    assert h.get("reuse") or "p" in h and h["id"].endswith("b"), (n, h)
    for k in ("reuse", "zoom", "chars"): h.pop(k, None)
    h.update(p=p, focus=[.5, .45], cy=.4, crop_fy=.4, move=["push", "pan_right", "pull", "pan_left"][n % 4]); seen.add(n)
    if c: h["chars"] = c
json.dump(e, open(P, "w"), ensure_ascii=False, indent=1)
print(len(seen), "second pictures; left as one:", [s["id"] + 1 for s in e["scenes"] if len(s["shots"]) == 1 or any(h.get("reuse") for h in s["shots"])])
