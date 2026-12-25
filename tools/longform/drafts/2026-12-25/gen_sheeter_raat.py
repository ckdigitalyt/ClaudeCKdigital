"""Winter nights (public 31 Dec 2026). Every scene has two different pictures (owner, 25 Dec: no picture held long)."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]
t = (R / 'drafts/2026-12-25/2_sheeter_raat_final.md').read_text()
N = {int(a): b.strip() for a, b in re.findall(r'^\*\*(\d+)\.\*\* (.+)$', t.split('## দ্রষ্টব্য')[0], re.M)}
CH = {1: 'শুধু মুখটুকু বাইরে', 5: 'খড়ের বিছানা', 11: 'একখানা কাঁথার ভেতরে', 18: 'কলকাতার হাড়কাঁপানো শীত', 26: 'আগুনের ধারে', 33: 'ভোররাতের গান'}
CHARS = dict(
 KHOKA="a Bengali boy of five, round face, medium brown skin, short black hair",
 BURO="the old harvester, a thin man of sixty-five, dark brown skin, short white beard, white cloth turban, in a brown cotton wrap over a white dhoti",
 MA="the young mother, a woman of twenty-eight, brown skin, a faded yellow handwoven cotton sari drawn over her black hair and wrapped fully round her shoulders",
 MAHENDRA="Mahendra, a thin Bengali boy of eight, light brown skin, close-cropped black hair, in a white dhoti and a cream cotton wrap",
 BABU="the Bengali gentleman, a man of thirty, brown skin, neat black hair, thin moustache, in a dark brown coat, white dhoti and grey wool shawl",
 BOU="the housewife, a Bengali woman of thirty-five, brown skin, black hair, an off-white handwoven cotton sari with a wide red border drawn over her head, a brown wrap round her shoulders",
 MEYE="the daughter, a Bengali girl of nine, brown skin, two short black plaits, a plain green cotton sari and a grey wrap round her shoulders",
 THAKUMA="the grandmother, a small Bengali woman of sixty-five, brown skin, fine wrinkles, grey hair in a small bun, a plain white cotton sari and a white shawl wrapped round her shoulders, bare wrists, bare neck, bare forehead")
K = "a large soft off-white kantha quilt of old saris with rows of small red running stitches, faded blue and red patches and one red lotus in the middle"
V = "a flat Bengal village of thatched mud huts, 1870s"
S = {  # scene: mood, first picture, second picture ((text, characters)), extras
1: ('hush', ("Close view inside a straw hut on a winter night, soft orange light: the boy lies asleep, buried to the chin in a big soft heap of dry light brown husk, only his peaceful round face showing", ['KHOKA']),
   (f"Blue winter night outside, wide view: one small round straw hut stands alone in a wide flat harvested field, white mist on the ground, a faint warm glow in its low doorway, a clear starry sky", []), dict(amb='wind', amb_gain=.16)),
2: ('reveal', ("At the low door of a small straw hut at night, warm firelight on his face: the old harvester sits wrapped in his brown cotton wrap, arms and hands inside it, laughing kindly with bright eyes", ['BURO']),
   ("Soft morning light over a wide flat field of ripe pulse crop in eastern Bihar, 1920s: a few small straw huts of harvesters in the distance, pale mist, a bullock cart standing by", []), {}),
3: ('hush', (f"Blue winter dusk over {V}: thin mist lies on the harvested fields, one line of smoke rises straight up, a few date palms", []),
   ("Night inside a poor mud-walled hut in Bengal, 1870s: a clay oil lamp on the floor, beside it an empty reed mat, bare smooth mud floor and wall, everything simple and still", []), dict(amb='crickets', amb_gain=.12)),
4: ('mystery', ("Close still life on a clean mud floor, warm light: a folded patched old kantha quilt, a tied sheaf of golden rice straw, and a little apart from them a wide round clay pot of glowing embers", []),
   ("Before dawn in a mud courtyard in Bengal, deep blue air: one small clay oil lamp burns on the ground, its light on a swept floor and the edge of a tall straw stack behind", []), {}),
5: ('mystery', ("A British doctor of fifty in a dark 1830s coat and white neckcloth, grey side whiskers, sits at a wooden table by a brass oil lamp, a quill in his right hand resting on a large blank sheet, thoughtful face, shuttered window behind, Dhaka, 1839", []),
   ("Inside a rich brick house in Bengal, 1840: a big carved wooden bed with a thick red cotton quilt and two plump white pillows, a brass oil lamp on a stand, rich shadows", []), {}),
6: ('hush', ("A neat simple bed on a mud floor in evening light from the door, Bengal, 1840: a thick layer of golden straw, a reed mat on it, one small pillow, one folded patched cotton cover", []),
   ("A tall silk-cotton tree, bare of leaves, with split pods full of white fluffy cotton, some white tufts drifting down in clear winter sunlight, a Bengal village path below", []), {}),
7: ('reveal', ("Extreme close view of the cut ends of a bundle of golden rice straw, the small round hollow tubes clearly showing, bright sunlight behind", []),
   ("Low close view along a mud floor at night: a thick soft layer of golden straw with a reed mat laid on it, warm lamp light glowing between the stalks, cool blue shadow on the bare floor in front", []), {}),
8: ('festive', ("Late golden afternoon in a mud courtyard, Bengal, 1870s: a farmer of forty in a white dhoti and cotton wrap, seen from behind, walks towards a hut door with one big sheaf of golden straw on his shoulder; a tall round straw stack beside him", []),
   ("Wide view of a mud courtyard in Bengal in winter sunshine, 1870s: a huge round golden straw stack as high as the thatched roof, heaps of fresh yellow rice grain on the swept floor, two brown cows resting", []), {}),
9: ('festive', (f"Seen from above in warm lamp light: three Bengali children lie side by side on a mat over golden straw under one cover, {K}, pulled up to their chins; the boy in the middle smiles smugly, a girl on the left and a boy on the right look at him crossly", []),
   ("Inside a mud hut in the evening, warm lamp light, seen from behind: three small Bengali children in cotton wraps race across the floor towards a straw bed under the far wall", []), {}),
10: ('festive', (f"Low view from the foot of a straw bed in warm lamp light: two small bare feet stick out from under {K}; at the far end, side by side, one child's face laughing and one child's face wide-eyed with shock", []),
   ("Night inside a mud hut, warm lamp light: a mother of thirty in a plain cotton sari, sitting by the wall wrapped in a shawl, turns her head with an amused, patient smile towards the bed", []), {}),
11: ('reveal', ("A sunny veranda of a mud house, Bengal, 1870s: several old soft cotton saris, white, faded blue and faded red, lie spread flat one on top of another on a reed mat, their edges showing as many thin layers, a woman of fifty in a plain cotton sari kneels at the far side smoothing the cloth with one palm", []),
   (f"Close view of {K}, neatly spread on a straw bed in soft morning light, thick and soft, its folded edge showing many thin layers of cloth", []), {}),
12: ('festive', ("Close still life in sunlight on a reed mat: the red border of an old white cotton sari, partly unpicked, with small loose curls of red, blue and black thread wound on three little bamboo sticks beside it, one brass needle", []),
   ("Morning in a mud courtyard, Bengal, 1870s: old faded cotton saris, white, red-bordered and blue, hang drying on a bamboo rail, moving in a light breeze, thatched hut behind", []), {}),
13: ('festive', ("Bright winter noon in a mud courtyard, Bengal, 1870s, wide view: four village women in cotton saris sit round one large white kantha spread over a reed mat, bent over their sewing, laughing together, long soft shadows", []),
   ("Close side view in winter sunshine: a Bengali woman of forty in a plain cotton sari laughs with her head thrown a little back, a white kantha over her knees, warm light on her shoulder, thatched roof behind", []), {}),
14: ('hush', ("Morning light at a hut door, Bengal, 1870s: a mother of twenty-eight in a plain cotton sari sits holding her baby close, the baby wrapped to the chin in a small soft faded kantha, one round black kajal dot on the side of the baby's forehead", []),
   ("Close view of a sleeping Bengali baby wrapped in a soft faded kantha of old saris, lying in a low cane cradle, one round black kajal dot on the side of the forehead, soft morning light", []), {}),
15: ('hush', (f"Night in a mud hut, warm lamp light: a boy of seven sleeps under {K}; beside him the grandmother sits wrapped in her white shawl, looking down at him with a tender closed-lip smile", ['THAKUMA']),
   ("Evening, soft warm light inside a mud house in Bengal: three women of one family, a mother of thirty, an aunt of forty and a grandmother of sixty-five, in three different old cotton saris, sit close together on a mat, smiling gently", []), {}),
16: ('reveal', ("Night, Bengal, 1880s: a young woman of twenty-five in a white sari with a blue border sits by a clay oil lamp, her head bent over a finely worked white kantha that covers her lap, a needle in her right hand, deep in thought", []),
   ("Close view of a finely worked white kantha: a red lotus in the middle, rows of tiny running stitches, a paisley border in red and blue, one brass needle with a red thread resting on the cloth, lamp light", []), {}),
17: ('hush', ("Daylight in a simple old Bengal room, 1880s: an elderly father of sixty-five with a white moustache, in a white dhoti and shawl, sits on a wooden cot with a white kantha with a paisley border over his knees, smiling down at it with moist eyes", []),
   ("Seen from behind: a young woman in a white sari with a blue border stands at the open wooden door of an old Bengal house in golden evening light, looking down an empty village road", []), {}),
18: ('festive', ("A sunny brick-paved courtyard in old Calcutta: a cotton-carder of forty in a checked lungi and a headcloth squats behind his long wooden bow, white cotton fluff flying all round him like mist; a small boy watches in wonder from a few steps away", []),
   ("Close view in bright sun: a great soft white heap of fresh fluffed cotton on a mat beside a folded new red quilt cover, a long wooden carding bow leaning on a brick wall, white tufts floating in the air", []), dict(sfx=[dict(kind='bell', at=.3, gain=.1)])),
19: ('mystery', ("A foggy winter evening in a narrow north Calcutta lane, 1870s, seen from behind: one man wrapped in a shawl from head to knee walks away with an oil lantern, old brick houses with green wooden shutters on both sides", []),
   ("An old Bengali gentleman of seventy with white hair, wrapped in a thick brown shawl, sits in a wooden armchair by an oil lamp in an old Calcutta room full of books, smiling at a memory", []), {}),
20: ('hush', ("Night in a high-ceilinged old Calcutta bedroom, 1870s: a wide round clay pot of dull red embers stands on the bare stone floor; well back from it two children wrapped in shawls stand beside a big wooden bed with a red quilt, their faces glowing", []),
   ("Close view of a wide round clay pot of grey ash and dull red embers on a bare stone floor in the dark, a thin pale wisp of smoke, a wooden window standing half open to the blue night behind it", []), {}),
21: ('festive', ("Close view in a big wooden bed, 1870s, lamp light: the boy Mahendra lies under a thick red quilt pulled up to his nose, only his wide eyes and close-cropped hair showing", ['MAHENDRA']),
   ("Night in an old Calcutta bedroom, 1870s: a heavy brown sackcloth curtain hangs in two thick layers over a tall window with wooden shutters, one corner lifted by the cold wind, a clay oil lamp on the floor", []), dict(amb='wind', amb_gain=.16)),
22: ('dawn', ("A misty early winter morning in old Calcutta, 1870s: the boy Mahendra stands on the brick steps of a wide pond with his cream wrap pulled tight round him, arms inside it, gardens with palms and a few tiled huts beyond", ['MAHENDRA']),
   ("Wide view of old Calcutta on a misty winter morning, 1870s: a large still pond, dense gardens of mango and coconut palms, a few tiled huts and one old brick house with arches, birds in a pale sky", []), dict(amb='wind', amb_gain=.12)),
23: ('dawn', ("Pale pink dawn in Bengal: a thatched mud hut in a flat village, a thin white dusting of frost all over its straw roof; a small boy in a cotton wrap, seen from behind, stands looking up at it", []),
   ("On the brick step of an old Calcutta house, 1870s: a jolly old man of seventy-five with a white moustache, wrapped in a checked shawl, tells a story with raised eyebrows; three children in wraps sit in front of him, seen from behind", []), {}),
24: ('reveal', ("A clear starry winter night over a flat open field in Bengal, 1830: long rows of small shallow clay dishes of water stand on a bed of straw, thin ice shining in the nearest ones, dark trees far off", []),
   ("Night in a flat open field in Bengal, 1830, seen from far away: four workers in white dhotis and wraps move along rows of shallow clay dishes with clay water pots on their hips, a great starry sky", []), {}),
25: ('mystery', ("Close view at dawn: one shallow clay dish on golden straw, a thin clear sheet of ice in it shining in the first light, the straw stalks glittering with frost", []),
   ("Warm lamp light, close view: a small Bengali child sleeps soundly on a mat over thick golden straw, a patched kantha up to the chin, the straw glowing gold beside the cheek", []), {}),
26: ('festive', ("A village courtyard at night, Bengal: three men of different ages, wrapped in cotton sheets with their arms inside, squat round a low fire of dry leaves and straw, faces glowing orange, a straw stack in the dark behind", []),
   ("Close view of a low fire of dry leaves, straw and thin twigs just catching flame on the bare ground of a dark courtyard, sparks and blue smoke rising", []), dict(amb='crickets', amb_gain=.12, sfx=[dict(kind='fire', at=1, gain=.1)])),
27: ('festive', ("Night in a village courtyard, seen from the side: a stout cheerful man of fifty wrapped in a white cotton sheet sits with his back to a low fire, eyes closed in bliss, orange light along his back", []),
   ("Night in a village courtyard: a thin man of forty and a boy of ten, wrapped in cotton sheets with their arms inside, sit facing a low fire, laughing, faces lit bright orange, their backs in blue darkness", []), dict(sfx=[dict(kind='fire', at=.5, gain=.1)])),
28: ('mystery', ("Night in a village courtyard: a grandfather of seventy with a white beard, wrapped in a grey shawl, leans forward telling a story with wide eyes, his face lit from below by a small heap of dying embers", []),
   ("Night: two small Bengali children wrapped together in one kantha, pressed close, eyes wide, looking to the side into the darkness, faint orange light on their faces", []), dict(amb='crickets', amb_gain=.14)),
29: ('hush', ("A wide flat harvested field under a starry sky, eastern Bihar, 1920s: a small straw hut with a low fire in front; the Bengali gentleman in his coat and shawl walks towards it, seen from behind", ['BABU']),
   ("Winter morning at a village tea place in Bengal: two small clay cups of steaming milky tea side by side on a wooden bench in soft golden light, mist behind", []), {}),
30: ('hush', ("Night beside a small straw hut in a flat field: the Bengali gentleman on the left and the old harvester on the right sit on either side of a low fire, wrapped in their shawls, talking warmly", ['BABU', 'BURO']),
   ("Inside a small round straw hut at night, soft orange light: a great soft heap of dry light brown husk fills the back of the hut up to the straw wall, a clay water pot beside it", []), {}),
31: ('hush', ("Inside a small straw hut at night, soft warm light: the young mother kneels beside a big heap of dry brown husk, looking down tenderly at the boy who sleeps in it, buried to the chin, only his round face showing", ['MA', 'KHOKA']),
   ("A Bengali writer of thirty-five with neat black hair and a thin moustache, in a white cotton tunic, sits writing at a small wooden table by an oil lamp in a forest bungalow, 1930s, dark trees outside the open window", []), {}),
32: ('reveal', ("Extreme close view of a heap of dry, light, curled brown husk in warm light, a few thin flakes floating up, the small hollow curls clearly showing", []),
   ("Close still life on a mud floor in warm sunlight: three things side by side, a small sheaf of golden straw, a folded patched kantha and a small heap of light brown husk", []), {}),
33: ('dawn', ("Before dawn on a misty river in Bengal: a lean boatman of fifty with a grey moustache sits in a small wooden ferry boat, a patched kantha wrapped round his whole body, a long bamboo pole lying beside him", []),
   ("Close view on the floor of a small wooden boat before dawn: a thick twist of straw smoulders red in a shallow clay bowl, a small clay tobacco pipe beside it, mist on the dark river behind", []), dict(amb='water', amb_gain=.14)),
34: ('dawn', ("Before dawn, dark blue starry sky: the housewife comes out of the low door of a mud hut carrying one small clay oil lamp on her palm, her face lit gold by it", ['BOU']),
   ("Before dawn at the door of a mud hut: the daughter stands wrapped in her grey wrap, half asleep, eyes nearly closed, hair untidy, golden lamp light on her cheek, dark blue air behind", ['MEYE']), dict(amb='crickets', amb_gain=.1)),
35: ('mystery', ("Close view of a dark swept mud courtyard before dawn: white rice flour sprinkled in a round patch, four small round dung balls set on it, each with a red vermilion dot and a few blades of green grass, a clay oil lamp burning beside", []),
   (f"Before dawn in a dark mud courtyard, wide view: five village women and girls in cotton saris and wraps stand close together in a half circle round one clay lamp on the ground, seen from behind, thatched huts and a dark blue starry sky", []), {}),
36: ('hush', ("Before dawn in a mud courtyard: the housewife, the daughter and the grandmother stand side by side, arms inside their wraps, looking down at one clay lamp on the ground, faces lit gold, tender, a big straw stack behind", ['BOU', 'MEYE', 'THAKUMA']),
   ("Close still life before dawn inside a Bengal kitchen: a big round black rice pot on a clay oven, a folded red-stitched kantha on a wooden chest beside it, one clay lamp, soft gold light", []), {}),
37: ('mystery', (f"Before dawn, seen from a little above, {V}: small clay lamps glow in six courtyards among mango trees and bamboo, thatched roofs and straw stacks in blue mist", []),
   ("Before dawn: a tall round golden straw stack in a dark courtyard, one clay lamp burning at its foot, white mist round it, dark blue starry sky", []), {}),
38: ('farewell', (f"First grey-gold light through a hut door: the daughter sleeps again on a straw bed under {K}, a small smile on her face; beside her the housewife, also asleep", ['MEYE', 'BOU']),
   ("Winter morning still life in a Bengal courtyard: a round thatched granary full of golden rice grain, a clay plate of white rice cakes steaming beside a clay oven, first sunlight", []), {}),
39: ('outro', ("Today: a Bengali woman of fifty in a cotton sari sits on a bed by a sunny window, an old faded patched kantha open over her lap, looking down at it with a warm smile", []),
   ("Today, soft winter sunshine on a rooftop in a Bengal town: one old faded patched kantha with red running stitches hangs over a rope to air, moving gently in the breeze, green trees beyond", []), {}),
}
CY = {1: .4, 2: .2, 5: .2, 9: .4, 10: .5, 14: .2, 15: .2, 16: .15, 17: .15, 19: .3, 21: .4, 26: .4, 27: .2, 28: .2, 30: .3, 31: .3, 33: .3, 34: .2, 36: .15, 39: .2}
TX = {5: [dict(text='১৮৪০', say='আঠারোশো চল্লিশ', pos='top_left', dur=2.6)]}
mv = ['push', 'pan_right', 'pull', 'pan_left']
sc = []
assert sorted(N) == sorted(S) == list(range(1, 40))
for n in sorted(N):
    m, a, b, x = S[n]
    out = []
    for k, (p, c) in enumerate((a, b)):
        cy = CY.get(n, .4) if k == 0 else .4
        out.append(dict(id=f's{n:02d}' + 'b' * k, p=p, **({'chars': c} if c else {}), move='push' if k == 0 else mv[(n + 1) % 4], focus=[.5, .45], cy=cy, crop_fy=cy))
    s = dict(id=n - 1, narration_bn=N[n], mood=m, gap=3.4 if n == 2 else .9 if m in ('mystery', 'reveal') else .8, **x, shots=out)
    if n in CH: s['chapter'] = CH[n]
    if n in TX:
        s['texts'] = TX[n]
        assert all(q['say'] in N[n] for q in TX[n])
    sc.append(s)
TITLE = "গায়ে লেপ নেই, কম্বলও নেই! ১৫০ বছর আগে শীতের রাতে বাঙালি ঘুমোতো কীভাবে?"
note = re.search(r'^তথ্যসূত্র: .+$', t, re.M).group(0).replace(' ছবিগুলি কল্পনায় আঁকা।', '')
desc = f"""ঘরে লেপ নেই, কম্বলও নেই। তাহলে ১৫০ বছর আগে হাড়কাঁপানো শীতের রাতে বাঙালি ঘুমোতো কীভাবে?

উত্তর আছে খড়ে, পুরোনো শাড়ির কাঁথায় আর এক মালসা আগুনে। আর ভোররাতের একটা গানে।

CHAPTERS

📚 {note}

RELATED

আপনার ছোটবেলার শীতের রাত কাটতো কিসের তলায়? কমেন্টে লিখুন।
SUBSCRIBE

How people in Bengal slept through winter nights about 150 years ago without quilts or blankets: rice straw, kantha made of old saris, a pot of embers and a song before dawn. Bengali history documentary.

ছবি ও কণ্ঠ কৃত্রিম বুদ্ধিমত্তার (AI) সাহায্যে তৈরি। ছবিগুলো কল্পনায় আঁকা।
#শীতেররাত #কাঁথা #বাংলারইতিহাস #সেকালেরগল্প #নকশিকাঁথা #গল্পজানলা"""
pk = (R / 'drafts/2026-12-25/2_sheeter_raat_packaging.md').read_text()
TP = re.search(r'^\s*> (.+)$', pk.split('### A. RECOMMENDED')[1].split('### B.')[0], re.M).group(1).split(' Three people only, two arms each')[0].strip()
FILM = "Real colour film photograph, a still from a beautifully shot 1970s Bengali period film, 35mm lens, natural skin with fine lifelike detail, soft warm amber light, gentle faded film tones, every face in crisp sharp focus"
TH = [dict(id='t1', style=FILM, p=TP), dict(id='t2', style=FILM, p=TP + ' Camera a little closer, faces very large')]
ep = dict(title="শীতের রাত", title_sub="বাংলা · ১৫০ বছর আগে", series='sekal', format='documentary', lane='history', keyword='সেকালের শীতের রাত',
 endcard="পরের ভিডিওতে আবার নতুন গল্প\nসাবস্ক্রাইব করে সঙ্গে থাকুন",
 style="Realistic classical oil painting, warm amber lamp light against cool blue winter air, soft natural colours, fine visible brushwork, true-to-life Bengali faces and proportions",
 setting="Rural Bengal and old Calcutta, India, winters between 1830 and 1920; the husk hut in eastern Bihar; the last scene today",
 paint_setting="Everything in the picture belongs to its own time and place, handmade and simple", characters=CHARS, voice_cast={},
 img_dir='tools/longform/sheeter_raat', seed=197, scenes=sc, thumb_art=TH,
 youtube=dict(title=TITLE, comment="আপনার ছোটবেলার শীতের রাত কাটতো কিসের তলায়? লেপ, কম্বল, নাকি কারও পুরোনো শাড়ির কাঁথা? লিখে জানান 🧡",
  tags=["শীতের রাত", "সেকালের শীত", "১৫০ বছর আগে শীত", "কাঁথা", "নকশি কাঁথা", "পুরোনো দিনের শীত", "গ্রামবাংলার শীত", "পৌষ মাস", "সেকালের গল্প", "বাংলার ইতিহাস", "অজানা ইতিহাস", "old bengal winter", "kantha history", "nakshi kantha", "how people slept in winter", "bengali documentary", "bangla itihas", "golpo janla", "গল্পজানলা"], description=desc),
 short=dict(scenes=[0, 1], title="লেপ নেই, কম্বল নেই! তবু ছেলেটা অঘোরে ঘুমোচ্ছে কীসের ভেতরে? 😲"), extra_shorts=[], prompt_mode='lean')
(R / 'episodes/sheeter_raat.json').write_text(json.dumps(ep, ensure_ascii=False, indent=1))
bl = [dict(t='লেপ ছাড়া', at=[30, 22], w=470, h=112, c='white'), dict(t='শীতের রাত!', at=[30, 142], w=600, h=150, c='yellow'), dict(t='১৫০ বছর আগে', at=[36, 306], w=330, h=76, c='white', bg='red')]
(R / 'episodes/sheeter_raat_thumb.json').write_text(json.dumps(dict(badge='', variants=[dict(art=f'tools/longform/sheeter_raat/{a}.jpg', focus=[.5, .5], grade='soft', badge=None, title=TITLE, blocks=bl) for a in ('t1', 't2')]), ensure_ascii=False, indent=1))
print(len(sc), 'scenes', sum(len(s['shots']) for s in sc), 'pictures', len(TITLE), 'title', len(desc), 'desc', sum(map(len, N.values())), 'chars'); print(TP[-300:])
