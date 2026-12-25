"""Old kitchen: a second, different picture for each scene that held one picture for 8-15 seconds (owner, 25 Dec 2026)."""
import json
P = "tools/longform/episodes/purono_rannaghar.json"
raw = open(P).read(); e = json.loads(raw)
V = "a flat village in rural Bengal, 1926"
B = {
"s05": ([], f"Close view before sunrise in the courtyard of {V}: a clean swept mud kitchen step with a round brass water pot full of clear water, a few red hibiscus flowers on a leaf beside it, the cold clay oven waiting in the dark doorway, first pale light"),
"s08": ([], "Close still life in a mud store room, Bengal, 1926: a small round cane measuring bowl heaped with white rice in front, a long-handled little brass oil ladle dripping golden mustard oil into a clay jar, a lump of dark brown jaggery on a leaf, warm side light"),
"s11": ([], "Close view of a wooden shelf in a mud store room, Bengal, 1926: an open round brass tin with only three white coconut balls left in it, crumbs of coconut beside it, a plump striped grey cat sitting next to the tin and looking at it"),
"s14": ([], "Close view from above, Bengal, 1926: a big round black pot of bubbling bright yellow dal on a clay oven, a pinch of white salt crystals and brown cumin seeds just falling on the surface, thick steam, orange glow below"),
"s16": ([], f"Misty early morning on the grassy bank of a pond in {V}: five village children wrapped in cotton shawls, seen from behind, jump with excitement as one big silver fish leaps out of the water in front of them, bright drops flying"),
"s17": ([], "Close still life in strong winter sun, Bengal, 1926: green mango pieces and small round brown jujube berries shining with mustard oil and red spice, spread on a flat cane tray on a mud wall, two clay jars beside it"),
"s18": ([], "Close low view in winter sun, Bengal, 1926: rows of small pointed white lentil dumplings drying on a white cotton cloth; a black crow stands at the edge of the cloth with its head tilted, looking at them, thatched hut behind"),
"s20": ([], "Wide quiet view of a village mud kitchen, Bengal, 1926: two low clay ovens in two opposite corners, far apart; the left one with a black iron pan of frying fish pieces and smoke, the right one clean, with a shining brass pot and one banana leaf beside it"),
"s22": (["JETHU"], "Close portrait in a sunny mud doorway, Bengal, 1926: Jethu looks sideways with one raised eyebrow and a teasing closed-lip smile under his thick black moustache, courtyard in soft light behind him"),
"s24": ([], "Close view of a round brass plate on a mud floor, Bengal, 1926: three small cooked dishes side by side, crisp thin golden-green fried gourd peel, a scoop of smooth cream seed paste with a green chilli, and dark brown cooked banana blossom with coconut, light steam"),
"s25": ([], "Close view, Bengal, 1926: one opened scorched green banana-leaf parcel on a clay plate, flat green broad beans in shining yellow mustard paste inside, steam rising, a clay griddle with one round white coconut flatbread on a clay oven behind"),
"s26": ([], "Close view on a winter morning, Bengal, 1926: a round black clay griddle on a low clay oven with one paper-thin white crepe cooking on it, edges curling, steam, a clay bowl of white batter beside it, soft misty light"),
"s27": ([], "Close view of a black iron pan on a clay oven, Bengal, 1926: many small diamond-shaped golden-brown lentil cakes frying in bubbling oil, a brass bowl of thin brown gravy with ginger beside it, warm firelight"),
"s29": ([], "Seen from the end of a long mud veranda, Bengal, 1926, winter noon light: a long row of fresh green banana leaves laid on the clean floor before empty reed mats, each with a small mound of white rice, a pinch of salt and a lime wedge, a clay water cup beside each"),
"s33": ([], f"Golden noon light, {V}, seen from behind: a tired traveller in a brown cotton wrap with a cloth bundle on his shoulder walks up a village path towards the open door of a thatched mud house, thin kitchen smoke rising from its roof"),
"s35": ([], "Close view in late golden light on a mud floor, Bengal, 1926: a big round black rice pot tilted on its side, almost empty, a little white rice left at the bottom, one green banana leaf with a very small portion beside it"),
"s36": ([], "Close still life in warm late sun on a palm mat, Bengal, 1926: an open round brass betel box with green heart-shaped betel leaves, small bowls of areca nut pieces and white lime, a pair of iron nut cutters, soft shadows"),
"s37": ([], "Close festive still life by lamp light, Bengal, 1926: a big bell-metal plate heaped with rolled thin white crepes and half-moon rice dumplings, a clay bowl of dumplings in thick creamy milk, a round cake of dark date-palm jaggery, a clay oil lamp"),
}
mv = ["pull", "pan_right", "push", "pan_left"]; n = 0
for s in e["scenes"]:
    for h in list(s["shots"]):
        k = h["id"]
        if k in B and len(s["shots"]) == 1:
            c, p = B[k]
            s["shots"].append(dict(id=k + "b", p=p, move=mv[n % 4], focus=[.5, .5], cy=.6, crop_fy=.6, **({"chars": c} if c else {}))); n += 1
CY = {"s29": .9, "s37": .9, "s39": .7, "s13": .8, "s39b": .8}
for s in e["scenes"]:
    for h in s["shots"]:
        if h["id"] in CY: h["cy"] = h["crop_fy"] = CY[h["id"]]
open(P, "w").write(json.dumps(e, ensure_ascii=False, indent=1 if raw.startswith('{\n "') else None))
ids = [h["id"] for s in e["scenes"] for h in s["shots"] if h["id"][:-1] in B and h["id"].endswith("b")]
print(n, ",".join(ids)); assert n == len(B), set(B) - {i[:-1] for i in ids}
