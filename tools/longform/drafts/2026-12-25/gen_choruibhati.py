import json,re
R='/home/user/ClaudeCKdigital/tools/longform/'
F='/tmp/claude-0/s/380597085091/scratchpad/picnic/script.md'
t=open(F).read()
N={int(a):b for a,b in re.findall(r'^\*\*(\d+)\.\*\* (.+)$',t.split('## দ্রষ্টব্য')[0],re.M)}
CH={1:'যে লরি থেমে যেতো',7:'যিনি রয়ে গেলেন',10:'ঘড়ঘড়, ঘড়াৎ!',16:'নদীর ধারে',23:'জলটা কি খুব ঠান্ডা?',26:'প্রথম পাত',32:'পঁচিশ বছর পরে'}
CHARS=dict(
 TUKU="Tuku, a thin Bengali girl of nine, medium brown skin, black hair in two short plaits tied with red ribbons, in a red hand-knitted woollen sweater over a plain blue cotton frock, white canvas shoes",
 THAKUMA="Thakuma, a small gentle Bengali grandmother of sixty-five, dark brown skin, fine wrinkles, grey hair in a neat low bun, in a crisp plain all-white cotton sari with an ash-grey woollen shawl round her shoulders, bare forehead, bare neck, bare ears and bare wrists",
 SUDHIR="Sudhir, a tall thin straight-backed Bengali schoolmaster of forty-five, medium brown skin, black-rimmed glasses, thick black moustache, neat short black hair, in a white dhoti, a white panjabi and a brown sleeveless sweater",
 ANWAR="Anwar, a stocky Bengali lorry driver of thirty, round friendly clean-shaven face, brown skin, short black hair, in a khaki shirt and grey trousers with a red and white checked muffler round his neck",
 NONTU="Nontu, a lanky Bengali youth of twenty, a big mop of black hair, in a mustard yellow sweater and brown bell-bottom trousers",
 TUKUMA="Tuku grown up, a Bengali woman of thirty-four, medium brown skin, one long black plait, in a green cotton sari with a brown woollen shawl",
 OLDANWAR="old Anwar, a stocky Bengali man of fifty-five, round friendly face, short white hair, short white beard, in a plain white shirt with a red and white checked muffler round his neck")
LORRY="an old 1960s Indian goods lorry with a rounded dark green bonnet and cab, round headlamps and a high open back with weathered wooden plank sides"
RIVER="a wide shallow pale winter river with broad flat sandbanks in the level red-earth country of Birbhum, Bengal"
TK='the girl Tuku'; TH_='the grandmother Thakuma'; SU='the tall man Sudhir'; AN='the lorry driver Anwar'; NO='the youth Nontu'
P=lambda p,c=(),move='push',cy=.35,f=(.5,.45),z=None:dict(p=p,c=list(c),move=move,cy=cy,f=f,z=z)
U=lambda r,move='pull',cy=.35,f=(.5,.45),z=1.3:dict(r=r,move=move,cy=cy,f=f,z=z)
fire=lambda at,g=.13:dict(sfx=[dict(kind='fire',at=at,gain=g)])
S={
1:('mystery',[P(f"Misty winter morning beside {RIVER}: {LORRY} stands still on a narrow earth road, its bonnet raised open, white mist drifting round the wheels, the pale river behind",(),'push',.4)],dict(amb='wind',amb_gain=.1)),
2:('mystery',[P(f"Dusk beside a winter river: {LORRY} seen from the front, both round headlamps glowing warm through the evening mist; in front of it {TK} stands seen from behind, small, looking up at it",['TUKU'],'push',.35)]),
3:('dawn',[P(f"Grey winter dawn in a simple small-town Bengali bedroom, 1974: {TK} kneels on the red cement floor beside a high wooden bed, bending down to look underneath it, one white shoe on the floor beside her, a window with wooden shutters behind",['TUKU'],'push',.45)]),
4:('mystery',[P("Close view of the wooden floor of an open goods lorry at dawn, 1974: big blackened cooking pots, an iron wok, a jute sack of potatoes, and a heavy brown canvas sheet with the four slim legs of a cane armchair sticking out from under it",(),'pan_right',.6)]),
5:('hush',[P("Close still life on a woven floor mat, Bengal, 1974: an open school drawing book with a child's simple crayon drawing of a long grey dam, a big blue lake and a yellow sun, short wax crayons scattered around it, soft window light",(),'push',.55)]),
6:('festive',[P(f"Evening in a small plain clubroom in a Bengal town, 1974, one hurricane lantern glowing on a wooden table: {NO} sits behind the table laughing with his head tilted back, one hand raised, bare lime-washed wall behind him",['NONTU'],'push',.25)]),
7:('farewell',[P("Early winter morning, 1974: a small grandmother of sixty-five, grey hair in a neat bun, in a soft plain all-white cotton sari, bare forehead and bare wrists, stands alone in the open wooden doorway of an old single-storey brick house in a small Bengal town, one hand raised in a wave, a gentle closed-lip smile, the long verandah beside her empty",(),'pull',.3)]),
8:('hush',[P(f"Night, warm light of a hurricane lantern in a small Bengal bedroom, 1974: a grandmother of sixty-five with grey hair in a bun, in a plain white sari, and {TK} sit side by side in bed under one red patchwork quilt, the grandmother leaning close to ask her something, both faces tender",['TUKU'],'push',.25)],dict(amb='crickets',amb_gain=.1)),
9:('festive',[P(f"Early misty morning in a small-town Bengal street, 1974: {SU} stands very straight beside {LORRY}, one finger raised, a stern look, an old wrist-watch on his other arm hanging at his side",['SUDHIR'],'push',.25)]),
10:('dawn',[P("Winter dawn at a village roadside in Birbhum, Bengal, 1974: a wide shallow round pan of golden-brown date-palm juice boils over a long clay oven with orange fire, thick white steam rising, slim date palms with small clay pots tied under their crowns in the mist behind",(),'pan_right',.55),U('s01','push',.35,(.4,.45),1.2)],dict(sfx=[dict(kind='fire',at=5,gain=.13)],amb='wind',amb_gain=.1)),
11:('reveal',[P(f"Early morning beside {RIVER}, 1974, wide view: {LORRY} has stopped at the side of an earth road high on the bank; far away across the water the long low line of a river barrage in the mist",(),'pan_right',.45)],dict(amb='water',amb_gain=.1)),
12:('mystery',[P(f"{AN} stands in front of {LORRY} with its bonnet raised open, facing us, holding up both his open palms black with soot, a helpless look on his round face, misty river behind",['ANWAR'],'push',.25)]),
13:('mystery',[P(f"Beside a green lorry on a misty river road, 1974: on the left {SU} scolds, one finger pointed, brows drawn together; on the right {AN} stands with his head bowed and hands behind his back, the corner of his mouth turned up in a hidden smile",['SUDHIR','ANWAR'],'push',.2)]),
14:('hush',[P(f"On a sandy river bank in winter morning light, 1974: {NO} sits on a full jute sack of potatoes, his forehead resting in both hands; beside him {TK} stands crying, rubbing one eye with her fist",['NONTU','TUKU'],'push',.3)]),
15:('festive',[P("On a sandy river bank in winter morning light, 1974: a jolly bald Bengali cook of fifty in a white sleeveless vest and white dhoti, a red-checked cotton cloth over one shoulder, stands beside a very big empty blackened cooking pot, holding a long iron ladle upright, smiling",(),'push',.25)]),
16:('festive',[P("Close view on river sand, winter morning, Bengal, 1974: a low oven of loose red bricks with bright orange fire and crackling wood, a wide iron pan on it full of small round golden-brown fritters frying in oil, a blackened kettle and small clay cups beside it, blue smoke drifting towards the pale river",(),'push',.6)],fire(.5)),
17:('festive',[P(f"Close portrait on a sunny river bank, 1974: {TK} looks up in surprise with wide dry eyes and full round cheeks, holding one golden-brown fritter in her hand near her chin, blurred pale river behind",['TUKU'],'push',.25)]),
18:('reveal',[P(f"Sunny winter morning on an earth road along a river, 1974: {TH_} sits upright and pleased in the seat of a cycle-rickshaw with a folded-back hood, a round tin box in her lap, seen from the side; the rickshaw stands still, its puller, a thin man in a checked lungi, standing at the handlebars",['THAKUMA'],'pan_right',.3)],dict(sfx=[dict(kind='bell',at=2,gain=.1)])),
19:('mystery',[P(f"On a sunny river bank, 1974, a green lorry behind them: on the left {TH_} looks up with a knowing sideways glance and closed lips; on the right {SU} looks away towards the river, his hands clasped behind his back",['THAKUMA','SUDHIR'],'push',.25)]),
20:('hush',[P(f"One empty old cane armchair with a round woven back stands alone on sunlit pale sand facing {RIVER}, long soft shadow, sparkling water, winter 1974",(),'push',.45)],dict(amb='water',amb_gain=.12)),
21:('festive',[P(f"{TH_} sits in a cane armchair on a sunny sandy river bank, laughing softly, one hand raised holding a white feathered shuttlecock, the other hand resting in her lap, winter 1974",['THAKUMA'],'push',.25)],dict(sfx=[dict(kind='crowd',at=6,gain=.08)])),
22:('festive',[P("Close view, winter noon on a river bank, Bengal, 1974: a very big blackened cooking pot of bubbling red-brown mutton curry with large halves of potato, thick steam rising, a long iron ladle resting in it, orange fire between red bricks underneath",(),'push',.55)],fire(.5)),
23:('hush',[P(f"Seen from behind on wide pale sand, soft winter light, 1974: {TH_} walks barefoot slowly towards the shining shallow river, one hand resting on the shoulder of {TK} who walks beside her",['THAKUMA','TUKU'],'push',.4)],dict(amb='water',amb_gain=.14)),
24:('reveal',[P("Close view of an old woman's two bare brown feet standing in clear shallow river water over rippled golden sand, the plain white hem of her cotton sari lifted just above the water, small bright ripples round her ankles, winter sun",(),'push',.55)],dict(amb='water',amb_gain=.18)),
25:('hush',[P(f"Close side profile of {TH_} against a bright wide winter river, eyes closed, calm and happy, a light wind lifting the edge of her grey shawl, 1974",['THAKUMA'],'push',.25)],dict(amb='water',amb_gain=.14)),
26:('festive',[P("Close view from above on a cloth spread over river sand, Bengal, 1974: a round plate of stitched green-brown sal leaves holding a mound of steaming white rice, mutton curry with potato, a spoon of dark red tomato chutney and one crisp round papad, a small clay cup of water beside it",(),'push',.6)]),
27:('reveal',[P(f"Winter noon on a sunny river bank, 1974: {SU}, a red-checked cotton cloth tied round his waist, bends forward and serves yellow khichuri with a ladle from a small shiny pot onto a leaf plate on a low wooden stool in front of {TH_}, who sits in a cane armchair looking up at him with shining eyes",['SUDHIR','THAKUMA'],'push',.25)]),
28:('hush',[P("Close view, warm winter sun, 1974: a ladle of soft yellow khichuri with green peas held over a round plate of stitched sal leaves that already holds a yellow mound of khichuri, steam rising, the white sari and grey shawl of an old woman out of focus behind",(),'push',.5),U('s27','push',.2,(.66,.4),1.36)]),
29:('mystery',[P(f"Late golden afternoon beside a green lorry on a river bank, 1974: {TH_} leans close to whisper into the ear of {AN}, who bends down to listen with wide embarrassed eyes, two round white coconut sweets in his open palm",['THAKUMA','ANWAR'],'push',.25)]),
30:('reveal',[P(f"Nightfall on a river bank, 1974: {LORRY} seen from the front, its two round headlamps throwing strong warm beams through the evening mist, the last red embers of a brick oven glowing on the sand in front",(),'push',.45)],dict(amb='crickets',amb_gain=.1)),
31:('hush',[P(f"Night, warm light of a hurricane lantern, 1974: a grandmother of sixty-five with grey hair in a bun, in a plain white sari, sits in bed under a red patchwork quilt telling a story, one hand lifted, her face glowing; {TK} beside her listens with her chin on her knees",['TUKU'],'push',.25)],dict(amb='crickets',amb_gain=.1)),
32:('festive',[P(f"Bright winter morning beside {RIVER}, 1975: {LORRY} stands at the side of the road with its bonnet raised; {NO} walks away from it towards the sand, laughing, a big cooking pot held in both arms",['NONTU'],'pan_left',.3)],dict(sfx=[dict(kind='crowd',at=6,gain=.08)])),
33:('dawn',[P("Winter morning, 1999: a small roadside tea stall with bamboo posts, a thatched roof and a clay oven, on a road above a wide pale river; {0} stands in front of it holding the hand of a little girl of seven with short black hair in a yellow sweater, pointing towards the river with her other hand".format('the woman Tuku'),['TUKUMA'],'pan_right',.35)]),
34:('reveal',[P("Winter morning, 1999: {0} stands behind the wooden counter of a small roadside tea stall, pouring steaming brown tea through a cloth strainer into a small clay cup, smiling warmly, a blackened kettle on a clay oven beside him".format('the old man Anwar'),['OLDANWAR'],'push',.25)]),
35:('reveal',[P(f"Night in a small-town lane, 1974, lit only by one hurricane lantern: on the left {SU} holds the lantern low in one hand, his face earnest and pleading; on the right {AN} listens, surprised, beside the dark side of a parked lorry",['SUDHIR','ANWAR'],'push',.22)],dict(amb='crickets',amb_gain=.1)),
36:('hush',[P(f"Night in an empty plain clubroom, 1974: {SU} sits alone on a long wooden bench, his hands resting in his lap, looking down in thought, one hurricane lantern burning low on the table beside him",['SUDHIR'],'push',.3)],dict(amb='crickets',amb_gain=.08)),
37:('reveal',[P(f"Winter dawn, 1974: {TH_}, dressed for an outing, sits waiting on the edge of the long empty verandah of an old brick house, a round tin box held in her lap with both hands, a secret closed-lip smile, first golden light on her face",['THAKUMA'],'push',.25)]),
38:('farewell',[P(f"Seen from behind in soft golden winter light, 1999: {'the woman Tuku'} and a little girl of seven with short black hair in a yellow sweater stand hand in hand, their feet in the clear shallow water of a wide pale river with sandbanks",['TUKUMA'],'pull',.4)],dict(amb='water',amb_gain=.15)),
39:('outro',[P("Golden sunset on a wide river bank, Bengal: one empty old cane armchair with a round woven back on the sand facing the shining river, an ash-grey woollen shawl over its arm, a thin line of blue smoke rising from the ashes of a small brick oven beside it",(),'pull',.45)],dict(amb='water',amb_gain=.12)),
}
TX={2:[dict(text='২৫ বছর পরে!',say='পঁচিশ বছর পরে',pos='top_left',dur=2.6)],4:[dict(text='চেয়ার কার?',say='পিকনিকে আবার চেয়ার',pos='top_left',dur=2.6)],3:[dict(text='সিউড়ি, ১৯৭৪',say='উনিশশো চুয়াত্তর',pos='top_left',dur=2.8)]}
sc=[]
for n in sorted(N):
    m,shots,*x=S[n]; x=x[0] if x else {}; out=[]
    for k,h in enumerate(shots):
        d=dict(id=f's{n:02d}'+('' if k==0 else 'bcd'[k-1]))
        if 'p' in h:
            d['p']=h['p']
            if h['c']: d['chars']=h['c']
        else: d['reuse']=h['r']
        d['move']=h['move']; d['focus']=list(h['f'])
        if h.get('z'): d['zoom']=h['z']
        d['cy']=d['crop_fy']=h['cy']; out.append(d)
    if len(out)==1 and len(N[n])>=120:
        a=out[0]; fx=.36 if n%2 else .64
        out.append(dict(id=a['id']+'b',reuse=a['id'],move='pull' if n%3 else 'push',focus=[fx,a['focus'][1]],zoom=1.36,cy=a['cy'],crop_fy=a['cy']))
    s=dict(id=n-1,narration_bn=N[n],mood=m,gap=.9 if m in('mystery','reveal') else .8); s.update(x); s['shots']=out
    if n==2: s['gap']=3.4
    if n in CH: s['chapter']=CH[n]
    if n in TX: s['texts']=TX[n]
    for tx in s.get('texts',[]): assert tx['say'] in N[n],(n,tx)
    sc.append(s)
assert sorted(N)==sorted(S),(set(N)^set(S))
T=[re.sub(r'\*\*RECOMMENDED:?\*\*:? ?','',x) for x in re.findall(r'^\d\. (.+)$',t.split('## Thumbnail')[0],re.M)]
DR=re.search(r'^তথ্যসূত্র: .+$',t,re.M).group(0).replace(' ছবিগুলি কল্পনায় আঁকা।','')
desc=f"""পরপর তিন বছর। একই পাড়ার পিকনিক, একই লরি, আর ঠিক একই জায়গায় এসে গাড়ি খারাপ! কেন? ছোট্ট টুকু উত্তরটা পেয়েছিল পঁচিশ বছর পরে।

খোলা লরি, ইটের উনুন, শালপাতায় মাংসভাত আর শীতের নদী। সেকালের এক চড়ুইভাতির গল্প।

CHAPTERS

📚 {DR}

RELATED

আপনার ছোটবেলার পিকনিক কোথায় হতো? কে রাঁধতেন? কমেন্টে লিখুন।
SUBSCRIBE

A Bengali winter picnic story, 1974: three years running, the picnic lorry breaks down at the same bend of the river. Why? A fictional story with real details of old Bengal picnics.

ছবি ও কণ্ঠ কৃত্রিম বুদ্ধিমত্তার (AI) সাহায্যে তৈরি। ছবিগুলো কল্পনায় আঁকা।
#চড়ুইভাতি #পিকনিক #সেকালেরগল্প #বাংলাগল্প #শীতকাল #গল্পজানলা"""
W="Winter 1974, Bengal"
THA=[dict(id='t1',chars=['ANWAR'],p=f"On the right, large, waist up: {AN} faces us holding up both open palms black with soot, lips pressed together, trying not to smile; behind him {LORRY} with its bonnet raised open. The left background is a plain pale misty winter river, {W}"),
 dict(id='t2',p=f"On the right, large: one empty old cane armchair on golden river sand facing the shining water, and beside it a very big blackened cooking pot steaming over a red brick oven with bright orange fire; behind them {LORRY}. The left background is a plain wide winter river in warm morning light, {W}"),
 ]
FIX=json.load(open('/tmp/claude-0/s/380597085091/scratchpad/picnic/fix.json'))
for h in [h for s in sc for h in s['shots']]+THA:
    if h['id'] in FIX: h['p']=FIX[h['id']]
for q in sc:
    if q['id']==27: q['shots'][1:]=[dict(id='s28b',reuse='s27',move='push',focus=[.66,.4],zoom=1.36,cy=.2,crop_fy=.2)]
for h in [h for s in sc for h in s['shots']]:
    if h['id']=='s28': h['chars']=['THAKUMA']
CYS=dict(s01=.6,s02=.75,s02b=.1,s05=.8,s05b=.8,s07=0,s07b=0,s09=0,s09b=0,s12=.05,s13=0,s13b=0,s15=0,s15b=0,s17=.02,s17b=.08,s18=.1,s18b=.1,s19=0,s19b=.2,s21=0,s21b=0,s23=.05,s23b=.05,s25=0,s25b=0,s28=.2,s28b=0,s27=0,s27b=0,s29=0,s29b=0,s30=.75,s32=.2,s32b=.2,s33=.2,s33b=.25,s34=0,s34b=0,s35=0,s35b=0,s36=.12,s36b=.15,s37=0,s37b=0,s38=.18,s38b=.2)
for q in sc:
    if q['id']==9: q['shots']=[dict(id='s10b',p="Early misty morning, 1974: an old dark green goods lorry drives along a dusty red-earth road beside a wide pale river, dust rising behind its wheels",move='pan_left',focus=[.5,.5],cy=.6,crop_fy=.6)]+q['shots'][:1]; q['sfx']=[dict(kind='fire',at=8,gain=.13)]
    if q['id']==11: q['shots'].append(dict(id='s12b',reuse='s12',move='push',focus=[.5,.7],zoom=1.36,cy=.85,crop_fy=.85))
    if q['id']==37 and len(q['shots'])>1: q['shots'][1]['focus']=[.45,.4]
    for h in q['shots']:
        if h['id'] in CYS: h['cy']=h['crop_fy']=CYS[h['id']]
ep=dict(title="শীতের চড়ুইভাতি",title_sub="সিউড়ি · শীত ১৯৭৪",series='sekal',format='story',lane='nostalgia',keyword='সেকালের চড়ুইভাতি',
 style="Realistic classical oil painting, warm golden morning light, soft natural colours, fine visible brushwork, true-to-life Bengali faces and proportions",
 setting="Suri town and the Mayurakshi river bank near Tilpara, Birbhum, West Bengal, India, winter 1974; the last part in 1999",
 paint_setting="Everything in the picture belongs to small-town West Bengal of its own year, simple and worn",characters=CHARS,voice_cast={},img_dir='tools/longform/choruibhati',seed=174,scenes=sc,thumb_art=THA,
 youtube=dict(title=T[0],comment="আপনার ছোটবেলার পিকনিকে এমন কেউ ছিলেন, যিনি দরজায় দাঁড়িয়ে শুধু হাত নাড়তেন? কোথায় যেতেন, কে রাঁধতেন? লিখুন 🌿",
  tags=["চড়ুইভাতি","শীতের পিকনিক","সেকালের পিকনিক","বনভোজন","পুরোনো দিনের কথা","বাংলা গল্প","নস্টালজিয়া","ছোটবেলার স্মৃতি","ঠাকুমার গল্প","মশানজোড়","সিউড়ি","বীরভূম","ময়ূরাক্ষী","শালপাতা","পাড়ার পিকনিক","bengali picnic","bengali nostalgia story","bangla golpo","golpo janla","গল্পজানলা"],description=desc),
 short=dict(scenes=[0,1],title="পরপর তিন বছর একই জায়গায় লরি খারাপ! কেন? 😲"),extra_shorts=[],prompt_mode='lean')
json.dump(ep,open(R+'episodes/choruibhati.json','w'),ensure_ascii=False,indent=1)
bl=lambda a,b,c:[dict(t=a,at=[36,30],w=520,h=130,c='yellow'),dict(t=b,at=[36,196],w=480,h=180,c='white'),dict(t=c,at=[36,604],w=300,h=76,c='white',bg='red')]
vb=lambda art,a,b,c,title:dict(art=f'tools/longform/choruibhati/{art}.jpg',focus=[.5,.5],badge=None,title=title,blocks=bl(a,b,c))
json.dump(dict(badge='',variants=[vb('t1','আবার খারাপ','লরি!','১৯৭৪-এর পিকনিক',T[0]),vb('t2','পিকনিকের লরিতে','চেয়ার কেন?','শীত, ১৯৭৪',T[1]),vb('s02','লরি থামলো','কেন?','১৯৭৪-এর পিকনিক',T[2])]),open(R+'episodes/choruibhati_thumb.json','w'),ensure_ascii=False,indent=1)
sh=[h for s in sc for h in s['shots']]; print(len(sc),len(sh),'painted',sum('p' in h for h in sh),[len(x) for x in T],sum(map(len,N.values())))
