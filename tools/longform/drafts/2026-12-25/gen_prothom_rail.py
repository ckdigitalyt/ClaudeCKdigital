import json,re,os
R='/home/user/ClaudeCKdigital/tools/longform/'
t=open(R+'drafts/2026-12-25/3_prothom_rail_final.md').read()
N={int(a):b.strip() for a,b in re.findall(r'^\*\*(\d+)\.\*\* (.+)$',t.split('## দ্রষ্টব্য')[0],re.M)}
CH={1:'কামরা সমুদ্রে, ইঞ্জিন অস্ট্রেলিয়ায়',10:'মন থেকে আঁকা কামরা',15:'টিকিটঘরের কাণ্ড',21:'পনেরোই আগস্ট, সকাল সাড়ে আটটা',27:'যা কেউ ভাবেনি',34:'জানলার ধারের ছেলেটা'}
CHARS=dict(
 RABI="Rabi, a slim Bengali boy of eleven, light brown skin, large dark eyes, close-cropped black hair, wearing a long dark blue coat buttoned to the neck and a round maroon velvet cap with gold thread work",
 FATHER="Debendranath, a tall dignified Bengali man of fifty-five, long grey-white beard, grey hair, wearing a long cream robe and a brown woollen shawl",
 HODGSON="Hodgson, a British engineer of forty, pale skin, brown side whiskers, wearing an 1850s black frock coat, grey waistcoat and white neckcloth",
 MOTA="the round holy man, a very fat dark-skinned Bengali Vaishnav man of fifty with a shaved head and a small topknot, wearing a saffron cotton wrap and a string of wooden beads",
 ROGA="the thin holy man, a very thin tall Bengali Vaishnav man of forty-five with rough hair, wearing a thick faded brown wrap and a string of wooden beads")
RA='the boy Rabi'; DE='the bearded father Debendranath'; HO='the engineer Hodgson'; MO='the round holy man'; RO='the thin holy man'
ENG="a small dark green 1850s steam engine with a very tall thin black chimney, a round polished brass dome, large spoked iron wheels and an open driver's platform"
CAR="small dark red wooden railway carriages like horse coaches on iron wheels"
RIVER="the wide calm Hooghly river in flat green Bengal"
P=lambda p,c=(),move='push',cy=.35,f=(.5,.45),z=None:dict(p=p,c=list(c),move=move,cy=cy,f=f,z=z)
U=lambda r,move='pull',cy=.35,f=(.5,.45),z=1.36:dict(r=r,move=move,cy=cy,f=f,z=z)
bell=lambda at,g=.12:dict(kind='bell',at=at,gain=g)
S={
1:('mystery',[P("A stormy dark sea at dusk, 1854: a three-masted wooden sailing ship leans hard in high waves, one very large load wrapped in tarpaulin and ropes on its open deck, rain and white spray",(),'pan_right',.5)],dict(amb='wind',amb_gain=.2)),
2:('reveal',[P("Wide view under grey monsoon clouds, Bengal, 1854: one new railway line, two shining iron rails on wooden sleepers, runs straight away from us through flat bright green rice fields to the far horizon, everything still and empty",(),'push',.6)]),
3:('mystery',[P("On the wide pillared verandah of an old Calcutta mansion, 1873: on the left a Bengali boy of thirteen in a white dhoti and white tunic stands with both arms spread wide, telling something with great drama; on the right a slim Bengali boy of eleven with close-cropped black hair, in a white tunic and dhoti, listens with wide eyes, his hands at his sides",(),'push',.2)]),
4:('hush',[P(f"{RA} stands on a railway platform, seen from the side, looking uneasily at a cloud of white steam drifting towards him, 1873",['RABI'],'push',.2)]),
5:('dawn',[P("A muddy country road between palm trees in Bengal, 1850s, early morning: a covered bullock cart with one driver goes slowly along, and behind it one barefoot man in a dhoti walks with a cloth bundle on his head",(),'pan_left',.5)]),
6:('mystery',[P("Flat rice fields in Bengal, 1854: one long iron rail lies on a fresh bank of brown earth in front; behind it two farmers in short white dhotis stand looking down at it with puzzled faces, their arms at their sides",(),'push',.35)]),
7:('festive',[P("A small new red brick railway bridge with one arch over a narrow canal in green Bengal, 1854; a long country boat with one boatman passes under the arch, soft morning light on the water",(),'push',.5)],dict(amb='water',amb_gain=.12)),
8:('mystery',[P("A wide flat pale sandbank at the mouth of a great river, 1854, grey morning: the broken wooden hull of a sailing ship lies tilted on the sand, and in front of it one big iron spoked carriage wheel is half buried in wet sand",(),'pan_right',.6)],dict(amb='water',amb_gain=.16)),
9:('festive',[P(f"A calm sunny blue bay in Australia, 1854: a wooden sailing ship lies at anchor with {ENG} tied with ropes on its deck; on the flat dry grass of the shore in front stand two brown kangaroos looking at it",(),'pan_right',.5)]),
10:('mystery',[P(f"{HO} stands alone at a tall window with green wooden shutters in Calcutta, 1854, his hands behind his back, looking out at the masts of ships on the river",['HODGSON'],'push',.2)]),
11:('reveal',[P(f"Night in a Calcutta office, 1854, the warm light of a brass oil lamp: {HO} bends over a wooden desk, a pencil in his right hand, his left hand resting on a large sheet of paper with a simple pencil drawing of a small railway carriage",['HODGSON'],'push',.25)]),
12:('festive',[P("An open thatched workshop in Calcutta, 1854, warm daylight: one Bengali carpenter in a white dhoti, bare-chested, pushes a wooden plane along a plank with both hands; beside him stands a half-built small wooden railway carriage on iron wheels, a black horse carriage in the shade behind, curls of wood shavings on the floor",(),'pan_right',.4)],dict(sfx=[dict(kind='knock',at=1.5,gain=.12)])),
13:('festive',[P(f"Wide view, Bengal, June 1854: {ENG} runs alone along a single track through flat flooded green rice fields, a long white trail of steam streaming behind it, dark monsoon clouds",(),'pan_left',.5)]),
14:('festive',[P("A flooded rice field in Bengal, June 1854: in front, seen from the side, one lean farmer in a short white dhoti stands staring with his mouth open, one hand on his wooden plough; on the left his two white bullocks run away splashing, tails up; far behind a small dark green steam engine passes with white steam",(),'push',.4)]),
15:('festive',[P("An office in old Calcutta, 1854: a tired Bengali clerk of forty in a white dhoti and white shawl sits behind a wooden table piled very high with folded blank papers tied in bundles, his cheek resting on one hand",(),'push',.25)],dict(sfx=[dict(kind='crowd',at=1,gain=.09)])),
16:('mystery',[P(f"The Calcutta bank of {RIVER}, 1854: a white paddle steamer with one tall black chimney waits at a wooden jetty; two passengers in white dhotis with cloth bundles on their shoulders walk towards it, seen from behind",(),'pan_right',.45)],dict(amb='water',amb_gain=.13)),
17:('festive',[P(f"On a river landing in Calcutta, 1860s, warm light: {MO} stands on the left, {RO} stands on the right, side by side, looking at each other",['MOTA','ROGA'],'push',.15)]),
18:('festive',[P("A big brass bell hangs from a wooden post at a river jetty in Calcutta, 1860s, bright morning; behind it, softly blurred, a plank ticket booth with a small square window and the backs of a waiting crowd in white and coloured clothes",(),'push',.35)],dict(sfx=[bell(.4,.2),dict(kind='crowd',at=2,gain=.12)])),
19:('festive',[P(f"Inside a small wooden ticket booth, 1860s: in front a Bengali clerk of thirty with a grey woollen scarf wrapped round his head and ears sits at his desk whistling with round lips, looking up happily; behind him, through a small square window, the worried face of {MO}",['MOTA'],'push',.2)]),
20:('festive',[P(f"Seen from behind on a wooden river jetty, 1860s: {MO} and {RO} stand side by side watching a white paddle steamer with a black chimney move away on the wide river",['MOTA','ROGA'],'pull',.3)],dict(amb='water',amb_gain=.13)),
21:('reveal',[P(f"Morning at a very small new railway station in Bengal, 1854: a plain low red brick shed with an iron-sheet roof beside one single track and one low platform; {ENG} with three {CAR} stands waiting, light steam, golden light",(),'pan_right',.5)]),
22:('mystery',[P("A very simple open-sided wooden railway wagon with a flat plank roof on posts, Bengal, 1854: two men in white dhotis sit on its plank floor with cloth bundles on their laps, looking out, green fields behind",(),'push',.4)]),
23:('festive',[P("Close view of one large spoked iron wheel of an 1850s steam engine on a shining rail, its thick steel rod beside it, white steam rolling low over the wet ground, morning light",(),'push',.55)],dict(sfx=[bell(.3,.2)])),
24:('festive',[P("Beside a railway line in a green field in Bengal, 1854: on the left a young mother in a white cotton sari with a red border holds a baby on her hip; on the right an old man with a white beard leans on a stick; both look in wonder at white steam blowing past from the left",(),'push',.2)],dict(sfx=[dict(kind='crowd',at=2,gain=.1)])),
25:('reveal',[P(f"Wide view along {RIVER}, 1854: {ENG} pulls four {CAR} along the green bank, past tall coconut palms and one old white house with arches, white steam in the blue sky",(),'pan_left',.5)]),
26:('hush',[P("Present day: a modern green and cream Indian suburban electric train stands at a clean sunny open platform in West Bengal, palm trees behind, blue sky",(),'pan_right',.5)]),
27:('mystery',[P("A wood-panelled office in Calcutta, 1853: two British gentlemen with side whiskers in black frock coats sit at a polished table with one rolled map between them; the one on the left rests his chin on his hand with a doubtful look, the other leans back with folded arms",(),'push',.25)]),
28:('festive',[P("Wide view from far away, Bengal, 1854, bright sunshine: a long open-sided wooden railway wagon with a plank roof is packed with small distant passengers in white dhotis, coloured saris and turbans, running through flat green rice fields",(),'pan_left',.5)],dict(sfx=[dict(kind='crowd',at=2,gain=.12)])),
29:('hush',[P("Three Bengali passengers sit side by side on a plank bench in an open-sided wooden railway wagon, 1854, all looking out to the left at green fields: an old Hindu pandit with white hair and a white shawl, a lean dark fisherman of thirty in a checked cloth, and a white-bearded Muslim scholar in a white cap and long white tunic",(),'push',.2)]),
30:('festive',[P("A long arched walkway covered with orange marigold garlands and green leaves leads down to a wide river, 1855, sunny winter morning; at its far end waits a white paddle steamer hung with flower garlands",(),'push',.4)],dict(sfx=[dict(kind='crowd',at=2,gain=.1)])),
31:('reveal',[P(f"In a quiet museum hall, soft window light: a beautifully kept small green 1855 steam engine with a very tall thin black chimney, polished brass dome and big spoked wheels stands alone on a short piece of track",(),'pan_right',.5)]),
32:('hush',[P("Close view of an old white Bengal kantha quilt with running stitches: in the middle a simple folk-art steam engine with two carriages embroidered in red and blue thread, stitched curls of smoke, one red lotus flower beside it",(),'push',.5)]),
33:('dawn',[P("Seen from behind on a wide flat winter field of tall dry grass in Bengal, 1910s: a thin girl of eleven in a simple faded sari and her small brother in a short dhoti run hand in hand towards the far horizon",(),'push',.5)],dict(amb='wind',amb_gain=.12)),
34:('mystery',[P(f"A railway platform near Calcutta, 1873: {DE} stands on the left, {RA} stands close beside him on the right looking up at a dark red wooden train carriage behind them, soft steam",['FATHER','RABI'],'push',.15)]),
35:('hush',[P(f"Inside a wooden railway carriage, 1873: {RA} sits very stiff and upright on a plain wooden bench, eyes wide, both hands resting on his knees",['RABI'],'push',.2)]),
36:('festive',[P(f"Close portrait beside the open window of a wooden railway carriage, 1873: {RA} pouts, let down and a little cross, eyebrows drawn up, green fields outside",['RABI'],'push',.15)]),
37:('reveal',[P(f"Seen from behind inside a wooden railway carriage, 1873: {RA} leans at the wide open window; outside, flat bright green fields, blue-green rows of trees and a shady village of thatched huts rush past in golden light",['RABI'],'push',.35)],dict(amb='wind',amb_gain=.1)),
38:('farewell',[P("Present day, inside an Indian train, warm light: a small Bengali child of five in a yellow shirt sits with nose close to the window, looking out at green fields; beside the child a grandfather of seventy with white hair and glasses, in a white panjabi, smiles at the same view",(),'push',.2)]),
39:('outro',[P("Golden evening, flat rice fields of Bengal: a train seen from far away curves gently towards a tiny country station with one big banyan tree, long warm light, birds in the wide sky",(),'pull',.5)]),
}
TX={2:[dict(text='১৮৫৪',say='আঠারোশো চুয়ান্ন',pos='top_left',dur=2.6)],16:[dict(text='টিকিটঘর কোথায়?',say='টিকিট কাটবেন কোথায়',pos='top_left',dur=2.6)],25:[dict(text='৯১ মিনিট!',say='একানব্বই মিনিট',pos='top_left',dur=2.6)],28:[dict(text='১,০৯,৬৩৪ জন!',say='এক লাখ',pos='top_left',dur=2.8)]}
FX=R+'drafts/2026-12-25/prothom_rail_fix.json'; FIX=json.load(open(FX)) if os.path.exists(FX) else {}
CYS=dict()
sc=[]
for n in sorted(N):
    m,shots,*x=S[n]; x=x[0] if x else {}; out=[]
    for k,h in enumerate(shots):
        d=dict(id=f's{n:02d}'+('' if k==0 else 'bcd'[k-1]))
        if 'p' in h:
            d['p']=FIX.get(d['id'],h['p'])
            if h['c']: d['chars']=h['c']
        else: d['reuse']=h['r']
        d['move']=h['move']; d['focus']=list(h['f'])
        if h.get('z'): d['zoom']=h['z']
        d['cy']=d['crop_fy']=h['cy']; out.append(d)
    if len(out)==1 and len(N[n])>=120:
        a=out[0]; fx=.36 if n%2 else .64
        out.append(dict(id=a['id']+'b',reuse=a['id'],move='pull' if n%3 else 'push',focus=[fx,a['focus'][1]],zoom=1.36,cy=a['cy'],crop_fy=a['cy']))
    for h in out:
        if h['id'] in CYS: h['cy']=h['crop_fy']=CYS[h['id']]
    s=dict(id=n-1,narration_bn=N[n],mood=m,gap=.9 if m in('mystery','reveal') else .8); s.update(x); s['shots']=out
    if n==2: s['gap']=3.4
    if n in CH: s['chapter']=CH[n]
    if n in TX: s['texts']=TX[n]
    for tx in s.get('texts',[]): assert tx['say'] in N[n],(n,tx)
    sc.append(s)
assert sorted(N)==sorted(S),(set(N)^set(S))
T=[re.sub(r'\*\*RECOMMENDED:?\*\*:? ?','',x) for x in re.findall(r'^\d\. (.+)$',t.split('## Thumbnail')[0],re.M)]
DR=re.search(r'^তথ্যসূত্র: .+$',t,re.M).group(0).replace(' ছবিগুলি কল্পনায় আঁকা।','')
desc=f"""কামরা খোয়া গেল সমুদ্রে। ইঞ্জিন ঘুরে এলো অস্ট্রেলিয়া। তবু ১৮৫৪ সালের ১৫ আগস্ট হাওড়া থেকে ছাড়লো বাংলার প্রথম রেলগাড়ি! কীভাবে?

টিকিটঘরের কাণ্ড, সাত আনার ট্রাক, আর এগারো বছরের রবীন্দ্রনাথের প্রথম রেলে চড়া। বাংলার প্রথম রেলের গল্প।

CHAPTERS

📚 {DR}

RELATED

আপনার জীবনের প্রথম রেলযাত্রা কোন স্টেশন থেকে কোন স্টেশন? কমেন্টে লিখুন।
SUBSCRIBE

Bengal's first train, 1854: the carriages were lost at sea and the engine travelled by way of Australia, yet the first passenger train left Howrah for Hooghly on 15 August 1854. Bengali history documentary.

ছবি ও কণ্ঠ কৃত্রিম বুদ্ধিমত্তার (AI) সাহায্যে তৈরি। ছবিগুলো কল্পনায় আঁকা।
#বাংলারইতিহাস #প্রথমরেলগাড়ি #হাওড়াস্টেশন #ভারতীয়রেল #সেকালেরগল্প #গল্পজানলা"""
TH=[dict(id='t1',p=f"On the right, very large, coming straight towards us along a railway track: {ENG}, dark smoke rising from the chimney and white steam round its wheels. Low in the left corner, small, a Bengali farmer in a white cotton tunic and white dhoti hurries away along the field path, looking back over his shoulder at the engine in astonishment, and two white bullocks trot ahead of him. The whole upper left half is plain bright sky over flat green rice fields, Bengal, 1854, golden light"),
 dict(id='t2',p=f"On the right, very large: the wooden deck of a three-masted sailing ship at a quay, with {ENG} standing on the deck, tied down with thick ropes. Low in the left corner, on dry golden grass, one brown kangaroo sits upright on its two big hind legs and tail, its two small front paws held at its chest, looking up at the engine. The whole upper left half is plain bright blue sky over a calm blue sea, 1854, strong sunny light")]
for h in TH: h['p']=FIX.get(h['id'],h['p'])
ep=dict(title="বাংলার প্রথম রেলগাড়ি",title_sub="হাওড়া · ১৮৫৪",series='sekal',format='documentary',lane='history',keyword='বাংলার প্রথম রেলগাড়ি',endcard="পরের ভিডিওতে আবার নতুন গল্প\nসাবস্ক্রাইব করে সঙ্গে থাকুন",
 style="Realistic classical oil painting, warm natural colours, soft monsoon and golden light, fine visible brushwork, true-to-life faces and proportions",
 setting="Bengal, India, 1854 and 1855, a documentary about the first railway from Howrah to Hooghly; ticket office scenes in the 1860s; young Tagore in 1873; two scenes today",
 paint_setting="Everything in the picture belongs to its own time and place, handmade and simple",characters=CHARS,voice_cast={},img_dir='tools/longform/prothom_rail',seed=185,scenes=sc,thumb_art=TH,
 youtube=dict(title=T[0],comment="আপনার জীবনের প্রথম রেলযাত্রা কোন স্টেশন থেকে কোন স্টেশন? সঙ্গে কে ছিলেন? লিখে জানান 🚂",
  tags=["বাংলার প্রথম রেলগাড়ি","প্রথম রেল ১৮৫৪","হাওড়া স্টেশন","হাওড়া স্টেশনের ইতিহাস","ভারতীয় রেলের ইতিহাস","রেলের ইতিহাস","পুরোনো কলকাতা","রবীন্দ্রনাথের ছোটবেলা","সেকালের গল্প","বাংলার ইতিহাস","অজানা ইতিহাস","first train in bengal","howrah station history","indian railways history","east indian railway","bengali documentary","bangla itihas","golpo janla","গল্পজানলা"],description=desc),
 short=dict(scenes=[0,1],title="ইঞ্জিন গেল অস্ট্রেলিয়া! তবু চললো বাংলার প্রথম রেল 😲"),extra_shorts=[],prompt_mode='lean')
json.dump(ep,open(R+'episodes/prothom_rail.json','w'),ensure_ascii=False,indent=1)
bl=lambda a,b,c:[dict(t=a,at=[30,22],w=470,h=112,c='white'),dict(t=b,at=[30,142],w=560,h=140,c='yellow'),dict(t=c,at=[36,604],w=330,h=80,c='white',bg='red')]
vb=lambda art,a,b,c,title:dict(art=f'tools/longform/prothom_rail/{art}.jpg',focus=[.5,.5],badge=None,title=title,blocks=bl(a,b,c))
json.dump(dict(badge='',variants=[vb('t1','বাংলার প্রথম','রেলগাড়ি!','১৭২ বছর আগে',T[0]),vb('t2','বাংলার প্রথম','রেলগাড়ি!','অস্ট্রেলিয়ায়?',T[0])]),open(R+'episodes/prothom_rail_thumb.json','w'),ensure_ascii=False,indent=1)
sh=[h for s in sc for h in s['shots']]; print(len(sc),len(sh),'painted',sum('p' in h for h in sh),[len(x) for x in T],sum(map(len,N.values())))
