"""Pictures rejected at review on 25 Dec 2026: described again, two versions each for the picnic."""
import json
L = "tools/longform/episodes/"
def load(n):
    raw = open(L + n + ".json").read(); return json.loads(raw), 1 if raw.startswith('{\n "') else None
def save(n, e, i): open(L + n + ".json", "w").write(json.dumps(e, ensure_ascii=False, indent=i))
K = {
"s18b": "Close low view in winter sun, Bengal, 1926: rows of small pointed white lentil dumplings drying on a wide white cotton cloth on the ground; one single glossy black crow stands at the edge of the cloth looking at them; behind it only a plain sunlit mud wall",
"s16b": "Misty early morning, a pond in rural Bengal, 1926: one big silver rohu fish leaping high out of the dark water in front of a lifted round cotton fishing net, bright drops flying, soft white mist and reeds behind, no people",
}
P = {
"s07b": ([], "Golden winter morning in a small-town Bengal lane, 1974, seen from behind: a dark green goods lorry with an open wooden back drives slowly away down the lane, its back crowded with cheerful men in sweaters and mufflers and women in shawls, seen from behind and waving, thin dust in the sunlight"),
"s09b": (["SUDHIR"], "Winter morning in a small-town Bengal lane, 1974, waist-up view: Sudhir stands very straight with both hands behind his back, a stern schoolmaster look over his glasses, one eyebrow raised, old tiled houses and soft mist behind him"),
"s14b": ([], "Close view on pale river sand, winter morning, 1974: an open school exercise book lying on the sand, on its page a child's simple pencil drawing of a long dam with a row of arches and wavy water, one stub of a pencil beside it, a jute sack of potatoes behind"),
"s26b": ([], "Close still life, sunny pale river sand, winter noon, 1974: a neat row of round stitched brown-green sal leaf plates on a long mat, each with steaming white rice, dark red mutton curry with potato, a spoon of red tomato chutney and one round crisp papad"),
"s29b": ([], "Golden late afternoon on an earth road along a river, Bengal, 1974, seen from behind: a cycle-rickshaw goes away under green trees; a thin rickshaw driver in a checked lungi sits on the bicycle saddle in front, pedalling; an old grey-haired woman in a white sari sits on the seat behind him under a folded black hood"),
"s33b": ([], "Close view of a small roadside tea stall by a river, Bengal, 1999: a dented aluminium kettle steaming on a clay coal stove, a row of small thick glasses of milky tea on a worn wooden counter, two glass jars of biscuits, a thatched roof edge above, a blue country bus blurred in the background"),
"s36b": ([], "Night inside an old Bengal house, 1974, seen from a dark room through one half-open wooden door: in the warm lantern light of the next room one grey-haired grandmother in a plain white sari sits on the edge of a bed, and one small girl lies in the bed under a red quilt listening to her"),
}
COOK = "On a sunny sandy river bank, 1974, seen from the waist up: a jolly completely bald Bengali cook of fifty with a round clean-shaven face, in a white sleeveless vest, a red-checked cotton cloth over one shoulder, smiling warmly, both arms hanging straight down at his sides out of view; behind him a very big blackened cooking pot on a few red bricks"
if __name__ == "__main__":
    e, i = load("purono_rannaghar")
    for s in e["scenes"]:
        for h in s["shots"]:
            if h["id"] in K: h["p"] = K[h["id"]]
    save("purono_rannaghar", e, i)
    e, i = load("choruibhati"); old = {t["id"]: t for t in e["thumb_art"]}; k15 = old["k15a"]
    e["thumb_art"] = [t for t in e["thumb_art"] if t["id"][0] not in "kq"]
    size = dict(thumb=False, size=[1536, 1024])
    for s in e["scenes"]:
        for h in s["shots"]:
            if h["id"] in P:
                c, p = P[h["id"]]; h["p"] = p; h.pop("chars", None)
                if c: h["chars"] = c
                e["thumb_art"].append(dict(id="r" + h["id"][1:3], p=p, **({"chars": c} if c else {}), **size))
    for v in "ab": e["thumb_art"].append(dict(k15, id="r15" + v, p=COOK, **size))
    save("choruibhati", e, i); print(k15)
