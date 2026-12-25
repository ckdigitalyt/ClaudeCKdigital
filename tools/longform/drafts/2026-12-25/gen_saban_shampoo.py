import json,re
R='/home/user/ClaudeCKdigital/tools/longform/'
import os
F='/tmp/claude-0/s/380597085091/scratchpad/soap/final.md'
if not os.path.exists(F): F=R+'drafts/2026-12-25/1_saban_shampoo_final.md'
if not os.path.exists(F): F=R+'drafts/2026-12-25/1_saban_shampoo.md'
t=open(F).read(); print('text from',F)
N={int(a):b for a,b in re.findall(r'^\*\*(\d+)\.\*\* (.+)$',t.split('## দ্রষ্টব্য')[0],re.M)}
CH={1:'শ্যাম্পুর গলি',4:'তেল দিয়ে শুরু',10:'ময়দা, জাফরান, কমলালেবু',16:'চুল ধোয়ার গোপন কথা',24:'ছাইয়ে কাচা কাপড়',31:'শ্যাম্পু কথাটা কোথাকার'}
LANE="a narrow lane of old north Calcutta in the 1870s between tall brick houses with green wooden shutters"
GHAT="broad worn brick steps going down to a wide calm river in the flat green plain of Bengal, 1870s"
# scene: mood, [(painted prompt | reuse id, move, zoom, cy, focus)], extras
P=lambda p,move='push',cy=.4,f=(.5,.45),z=None:dict(p=p,move=move,cy=cy,f=f,z=z)
AR=lambda file,move='push',f=(.5,.5),z=1.12:dict(r='s35',a='tools/longform/archive/saban_shampoo/'+file,move=move,cy=.5,f=f,z=z)
U=lambda r,move='push',cy=.4,f=(.5,.45),z=1.35:dict(r=r,move=move,cy=cy,f=f,z=z)
S={
1:('mystery',[P(f"Early golden morning in {LANE}, the tall brick walls filling the picture to its top edge: a small open spice shop on the right, wide cane baskets heaped with dried brown roots, bark and seeds on its wooden ledge, a shopkeeper of fifty in a white dhoti and a cream cotton shawl sitting cross-legged behind them; an elderly maidservant, seen from behind, walks away down the lane, wrapped in one plain white cotton sari drawn over her head and round both shoulders, her thin arms bare, a small cane basket on her hip",'pan_right',.5)]),
2:('mystery',[P("Seen from behind, a woman sits on the stone steps of a village pond in Bengal, 1870s, her arms bare, wrapped in one white cotton sari with a red border drawn round her back and both shoulders, her loosened glossy black hair falling straight down past her waist, soft morning light on the still green water, banana plants on the far bank",'push',.3),P("Close view on a grey stone slab beside a village pond in Bengal, 1870s: a crumpled heap of unbleached white cotton cloth splashed with brown field mud, a round brass water pot standing beside it, green water behind",'pan_left',.8)]),
3:('reveal',[P("Close still life on an old wooden plank in soft window light, Bengal, 1870s, three things side by side with space between them: on the left a thick pale green cut piece of banana stem showing its layered rings, in the middle a flat dark brown hard round cake of pressed mustard seed, on the right a smooth wet lump of grey-brown river clay",'pan_right',.7)]),
4:('festive',[P("A river landing at Dhaka in eastern Bengal, 1840, bright morning, seen from behind: a bare-chested porter of thirty in a knee-length white dhoti, a folded cotton cloth over one shoulder, carries on his head one round cane basket piled with plain cream-coloured round balls of soap, steadying it with one hand, walking towards a wooden country boat with a curved bamboo-mat hood moored at the muddy bank, a few old brick houses with arches along the flat riverbank",'pan_right',.4)]),
5:('dawn',[P("A wide level green meadow beside a broad river near Dhaka in Bengal, 1840: many very long strips of fine sheer white muslin spread flat on the grass in neat parallel rows, shining in the sun; one bare-chested washerman of forty in a white dhoti with a cotton cloth tied round his head bends to straighten the edge of a strip",'pan_left',.6)]),
6:('hush',[P("Close still life in warm morning sun on a mossy brick bathing step, Bengal, 1870s: a small shallow round red clay bowl brimming with clear golden mustard oil, a few drops of oil shining on the brick, a folded red-checked cotton cloth beside it, sparkling green pond water behind out of focus",'push',.6)],dict(amb='water',amb_gain=.12)),
7:('dawn',[P("Wide view of a quiet village pond in Bengal, 1870s, low morning sun: a lean farmer in a short white dhoti, seen from behind, his bare brown back shining with golden oil, walks down the grassy bank into the green water up to his knees, his arms hanging at his sides; a red-checked cotton cloth and a small clay oil pot left on the grass, thatched huts and coconut palms far across the pond",'push',.25)],dict(amb='water',amb_gain=.1)),
8:('mystery',[P("Inside an open thatched shed in a Bengal village, 1870s: a waist-high thick round wooden mortar carved from one tree trunk stands in the middle of the earth floor, a stout wooden pestle leaning in it and tied by rope to a long horizontal wooden beam; one small brown humped zebu bullock with a strip of cloth over its eyes, seen from the side, pulls the beam round the mortar; golden dust in the light",'pan_right',.5)]),
9:('reveal',[P("Close still life on a mud floor, Bengal, 1870s: a hard flat round dark brown cake of pressed mustard seed broken in two, one half soaking in a wide red clay bowl of water and softening into crumbs, the other half on the rim of the bowl, a few more dark round cakes stacked beside it",'push',.7),U('s08','push',.6,(.4,.5))],dict(texts=[dict(text='খোল!',say='খোল',pos='top_left',dur=2.4)])),
10:('hush',[P("In a quiet room of a north Calcutta house, 1929: on the left a Bengali scholar of sixty with short white hair, wrapped in a plain cream cotton shawl over a white dhoti, sits cross-legged on a floor mat, talking, one hand resting on his knee; on the right, seen from behind, a young man of twenty-five in a white dhoti and cotton shawl bends over a low wooden desk, writing down his words; tall open green wooden shutters and soft daylight behind them",'push',.2)]),
11:('dawn',[P("On the shaded inner verandah of a north Calcutta brick house, 1870s, seen from the side: a woman of thirty, bare arms, wrapped in one white cotton sari with a red border drawn over both shoulders, white shell bangles on her wrists, sits on a low wooden stool and rubs soft pale yellow dough on the back of a bare-chested boy of six in a small white dhoti, who stands in front of her facing away, his eyes squeezed shut; a brass bowl of the same dough on the floor",'push',.35)]),
12:('festive',[P("Very close view on the smooth dark stone floor of a Bengali store-room, 1870s: a wide brass bowl of soft pale yellow flour paste with thin deep-red saffron threads lying on top, a small brass bowl of thin white milk and a heap of golden gram flour beside it, clay jars in the shadow behind",'push',.7)]),
13:('festive',[P("A slim Bengali boy of ten in a knee-length white cotton dhoti and a white cotton tunic, both smeared with brown earth, his arms and cheeks dusty with earth, walks smiling into the large pillared inner courtyard of a grand old Calcutta mansion with green shutters, 1871, early morning light",'push',.3)]),
14:('reveal',[P("Close still life on a stone verandah floor, Calcutta, 1870s: a flat grey stone grinding slab with a short plain cylindrical stone roller, thick in the middle with both ends rounded, lying across it, a mound of cream-white almond paste in front of the roller, a brass bowl of thick milk cream, a small pile of whole brown almonds and curling strips of bright orange peel, soft morning light",'pan_left',.7)]),
15:('festive',[P("Playful still life on a wooden shelf in warm light, Calcutta, 1870s: a neat row of five small round red clay jars, each mouth covered with white cloth tied with string, and in front of them a brass plate of small flat disc-shaped pale cream sweets of pressed fresh cheese, each with a simple pressed flower pattern",'pan_right',.6),U('s13','push',.0,(.5,.35))]),
16:('mystery',[P("In a sunny brick courtyard in Calcutta, 1870s, a woman of twenty-eight, wrapped in one white cotton sari with a red border drawn round her body and both shoulders, her arms bare, sits on a mat with her back to us; behind her an older woman of fifty, bare arms, wrapped the same way in a white cotton sari with a thin green border, kneels and draws a wooden comb down through the seated woman's shining, oiled, waist-long black hair",'push',.3)]),
17:('dawn',[P(f"Winter midday on a low earthen river bank in the flat green plain of Bengal, 1870s, close view from the side: an elderly Bengali woman of sixty-five in one plain white cotton sari drawn over both shoulders sits on a thick weathered wooden log at the water's edge, her head bent forward, both hands raised to her head, all her fingers buried in her loose silver hair that is thickly coated with smooth wet grey clay, a round brass water pot beside her",'push',.35)],dict(amb='water',amb_gain=.12)),
18:('reveal',[P("Close view, Bengal, 1870s: a shallow round red clay bowl full of smooth silky wet grey-brown river clay, its shining surface stirred into soft swirls, standing on a wet stone at the edge of a green river, a thin trail of clay running down the outside of the bowl, soft sunlight, blurred water behind",'push',.6)],dict(amb='water',amb_gain=.12)),
19:('mystery',[P("Close view from slightly above, Bengal, 1870s: a wide round brass tray on a dark wooden floor with seven small separate heaps of dried herbs, pale roots, brown bark, black seeds, dried rose petals, golden flour and green leaves, a small stone pestle beside it, low side light",'pan_right',.6)]),
20:('reveal',[P("A serene Bengali woman of thirty, eyes half closed, relaxed smooth brow and a soft closed-lip smile as she enjoys the scent of her hair, in a cream cotton sari with a dark red border stands at a tall open window with green wooden shutters in an old Calcutta house, about 1900, drying her long damp black hair with a white cotton cloth held in both hands, soft evening light on her face",'push',.15)],dict(texts=[dict(text='মাথাঘষা!',say='মাথাঘষা',pos='top_left',dur=2.8)])),
21:('reveal',[P(f"At a small open spice shop in {LANE}, brick walls filling the background: a shopkeeper of fifty in a white dhoti and cream cotton shawl sits cross-legged on the wooden ledge behind cane baskets of dried brown roots, bark and seeds, one hand holding up a small brass balance with two round pans, his other hand hidden in his shawl; an elderly maidservant of sixty in a plain white cotton sari drawn over her head and shoulders stands before him, seen from behind, watching the scales",'push',.3)]),
22:('hush',[U('s01','pan_left',.8,(.75,.7),1.4),U('s21','push',.9,(.5,.8),1.4)]),
23:('festive',[P("Close view on a woven grass mat in an old Calcutta house, 1870s: a wide-toothed dark wooden comb, a small round brass bowl of clear coconut oil, an open half of a coconut and a few cloves and small green cardamoms, bright morning light from one side",'push',.7),U('s16','pull',.1,(.5,.3))]),
24:('mystery',[U('s02b','push',.9,(.4,.6),1.4),P("Close view in a Bengal village kitchen yard, 1870s: a plain white cotton cloth stained with dark cooking soot and yellow turmeric hangs over a bamboo pole; behind it on the mud floor a very low hand-shaped clay hearth, a horseshoe-shaped ridge of mud only knee-high with firewood pushed in at the front, and one round soot-black clay cooking pot sitting on top",'pan_right',.4)]),
25:('reveal',[P("In a village yard in Bengal, about 1810: a washerman of forty in a white dhoti squats beside a shallow earthen pit in which dry brown banana stems burn slowly down to soft white ash, thin smoke rising, tall green banana plants behind him",'push',.4)],dict(sfx=[dict(kind='fire',at=5,gain=.14)],texts=[dict(text='কলাগাছের ছাই!',say='কলাগাছ পোড়া ছাই',pos='top_left',dur=2.8)])),
26:('festive',[P("A big round soot-black pot of white cotton cloth boiling in cloudy grey water over a wood fire on a riverbank in Bengal, 1870s, thick white steam, a long wooden stick resting across its mouth",'push',.6),P("A strong Bengali washerman of thirty-five in a white dhoti stands knee-deep at the edge of a wide river, 1870s, both hands gripping one twisted wet white cloth raised high above his head, a slanting grooved wooden washing board before him, water drops flying in the sunlight, flat green far bank",'punch',.2)],dict(sfx=[dict(kind='fire',at=1,gain=.14)],amb='water',amb_gain=.12)),
27:('mystery',[P("Close view against a mud wall, Bengal village, 1870s: a round red clay pot stands on a low bamboo tripod and drips clear pale amber water from a small hole in its base into a wide clay bowl below; beside it a green banana leaf with a heap of soft pale grey ash",'push',.6),U('s26','pan_left',.3,(.5,.4))]),
28:('dawn',[P("Close still life in a Dhaka village, 1840: a round cane basket full of bright orange-yellow safflower blossoms, a folded cotton cloth dyed soft rose-orange beside it, and a small clay bowl of pale grey ash, on a mud floor in sunlight",'pan_right',.7)]),
29:('festive',[P("A sunny village yard in Bengal, 1870s: a farmer's wife of thirty, bare arms, wrapped in one white cotton sari with a red border drawn round her body and over both shoulders, white shell bangles on her wrists, spreads a clean bright white cloth over a low bamboo fence with both hands, smiling softly; one small brown humped zebu cow stands calmly beside a thatched shed behind her",'push',.35)]),
30:('reveal',[P("Close still life on a mud floor against a smooth mud wall, Bengal, 1870s: two round red clay pots side by side, the left one brimming with clear golden mustard oil, the right one filled with cloudy pale grey water, an empty soot-black iron pot standing between and behind them, warm side light",'push',.7)]),
31:('festive',[P("A festive market stall in Calcutta, 1881, lit by brass oil lamps with small open flames: on the counter small plain oval cakes of pink, cream and pale green soap stacked in little pyramids beside wooden combs and round hand mirrors; a Bengali man of thirty-five in a white dhoti and cream shawl holds one soap cake near his nose, smelling it with pleasure",'pan_left',.45)],dict(sfx=[dict(kind='crowd',at=1,gain=.09)])),
32:('dawn',[P("Inside a small brick workshop in Calcutta, 1920s: a Bengali workman of thirty in a white dhoti and white cotton vest stacks plain smooth dark green bars of soap on an open wooden rack, a bunch of fresh neem leaves lying on the table beside him, light from a high window",'push',.35)]),
33:('mystery',[P("Still life on a wooden windowsill, about 1900: one plain clear glass bottle with a cork, filled with pale golden liquid, standing alone, and behind it through the open window a bright misty sea",'push',.5)]),
34:('reveal',[P("Under a great banyan tree in northern India, late eighteenth century: a barber of forty in a white dhoti, tunic and small white turban stands behind a man of fifty who sits on a low stool in a white tunic, pressing the seated man's shoulders with both hands; the seated man's eyes are closed in relief",'push',.25)],dict(texts=[dict(text='চাঁপো = শ্যাম্পু!',say='চাঁপো মানে',pos='top_left',dur=3.0)])),
35:('festive',[P("The seafront of Brighton in England, 1820s: a lean elderly Indian gentleman with a clean-shaven dark brown face stands at the open door of an elegant cream-coloured bath-house, one hand held out in welcome; he wears a dark red turban with a white pattern, a high white neckcloth, an open dark red velvet jacket with short sleeves over a long cream silk coat with small flowers, a gold-striped waist sash, dark green trousers and red shoes; a grey-green sea and pebble beach beside the house",'pan_right',.3),AR('dean_mahomed.jpg','push',(.5,.3),1.45),U('s35','push',.3,(.35,.45),1.25)],dict(amb='water',amb_gain=.12)),
36:('reveal',[AR('shampooing_1822.jpg','push',(.5,.3),1.15),AR('dedication_1823.jpg','push',(.5,.35),1.3),P("Close still life in a bath-house room in England, 1822: a small brown leather-bound book with a plain cover lying closed on a polished table, beside it a white china basin of steaming water and a stack of folded plain white linen cloths, soft grey daylight",'push',.6)]),
37:('farewell',[P("A three-masted sailing ship with cream sails glides up the wide calm Hooghly river towards Calcutta at sunset, 1850s, a long flat riverbank with palms and low pale pillared buildings in the distance, golden light on the water",'pan_left',.5)],dict(amb='water',amb_gain=.14)),
38:('farewell',[P(f"Winter afternoon sun on {GHAT}: three Bengali women, bare arms, each wrapped in one white cotton sari with a coloured border drawn round her body and both shoulders, sit apart on the steps, their long damp black hair spread over their backs to dry, talking and smiling together",'push',.4),U('s17','pull',.3,(.5,.4),1.3)],dict(amb='water',amb_gain=.12)),
39:('outro',[P("In winter morning sun on the verandah of a village house in Bengal, 1950s, seen from the side: a silver-haired grandmother of sixty-five in a plain white cotton sari sits on a low stool directly behind her granddaughter of ten, who sits on the floor in a simple blue cotton frock with her back to the grandmother, hands in her lap, looking out to the left; the grandmother draws a wooden comb down the long black hair on the girl's back; both smile softly with closed lips",'push',.2),U('s38','pull',.15,(.5,.35),1.15)]),
}
sc=[]
for n in sorted(N):
    m,shots,*x=S[n]; x=x[0] if x else {}; out=[]
    for k,h in enumerate(shots):
        d=dict(id=f's{n:02d}'+('' if k==0 else 'bcd'[k-1]))
        if 'p' in h: d['p']=h['p']
        else: d['reuse']=h['r']
        if h.get('a'): d['archive']=h['a']
        d['move']=h['move']; d['focus']=list(h['f'])
        if h.get('z'): d['zoom']=h['z']
        d['cy']=d['crop_fy']=h['cy']; out.append(d)
    if len(out)==1 and len(N[n])>=120 and 'p' in out[0]:  # a second framing, so no picture holds for more than ~8 s
        a=out[0]; fx=.36 if n%2 else .64
        out.append(dict(id=a['id']+'b',reuse=a['id'],move='pull' if n%3 else 'push',focus=[fx,a['focus'][1]],zoom=1.36,cy=a['cy'],crop_fy=a['cy']))
    s=dict(id=n-1,narration_bn=N[n],mood=m,gap=.9 if m in('mystery','reveal') else .8); s.update(x); s['shots']=out
    if n==3: s['gap']=3.4
    if n in CH: s['chapter']=CH[n]
    for tx in s.get('texts',[]): assert tx['say'] in N[n],(n,tx)
    sc.append(s)
SARI="one long unstitched white cotton sari with a wide red border wrapped round her body and drawn over both shoulders like a shawl, white shell bangles on her wrists"
PLANK="In front along the bottom, very close and large: a brass bowl of pale yellow paste, a dark brown round cake of pressed mustard seed and strips of orange peel on a wooden plank"
TH=[dict(id='t1',p=f"On the right, large, a Bengali woman of thirty in {SARI}, sits on river steps, turned towards us with a calm curious closed-lip look, both hands pressing smooth wet grey clay into her very long loose black hair that falls over one shoulder. {PLANK}. The left background is a plain calm deep green river in shade, Bengal, 1870s"),
 dict(id='t2',p="On the right, large, a strong Bengali washerman of thirty-five in a white dhoti stands in a river with one snow-white wet cloth raised in both hands, bright water drops flying in the sun. In front along the bottom, very close and large: a heap of soft white ash and a thick cut pale green banana stem on a wooden plank. The left background is plain dark green water in shade, Bengal, 1870s"),
 dict(id='t3',p=f"Close portrait on the right half: a Bengali woman of thirty, seen from the chest up, bare arms, wrapped in one white cotton sari with a wide red border drawn round both shoulders, white shell bangles, looks straight at us with wide bright eyes and a small closed-lip smile; her long black hair is thickly coated with smooth wet shining grey clay from the crown down over her shoulder, and one hand spreads the clay through it. {PLANK}. The left background is a plain calm deep green river in shade, Bengal, 1870s")]
T=[re.sub(r'\*\*RECOMMENDED:\*\* ','',x) for x in re.findall(r'^\d\. (.+)$',t.split('## Thumbnail')[0],re.M)]
desc=f"""সাবান নেই, শ্যাম্পু নেই। তবু ১৫০ বছর আগে বাঙালি চুল, গা আর কাপড় পরিষ্কার রাখতো কী দিয়ে?

কলাগাছের ছাই, তেলের ঘানির খোল, নদীর মাটি আর কলকাতার এক আশ্চর্য গলি। আর শেষে জানুন, শ্যাম্পু শব্দটা এসেছে কোন দেশ থেকে।

এই ভিডিওতে:
• স্নানের আগে সর্ষের তেল কেন?
• ময়দা, জাফরান, বেসন আর কমলালেবুর খোসার রূপটান
• মাথাঘষা: সেকালের বাংলার শ্যাম্পু
• কলাগাছের ছাইয়ে কাপড় সাদা হতো কীভাবে
• চাঁপো থেকে শ্যাম্পু

CHAPTERS

📚 {re.search(r'^তথ্যসূত্র: .+$',t,re.M).group(0).replace(' ছবিগুলি কল্পনায় আঁকা।','')}

RELATED

আপনার ঠাকুমা বা দিদিমা চুলে কী মাখতেন? কমেন্টে জিনিসটার নাম লিখে জানান।
SUBSCRIBE

How did people in Bengal wash their hair, skin and clothes before soap and shampoo? Plantain ash, mustard cake, river clay, the spice lane of old Calcutta, and the Indian word behind "shampoo". Bengali history documentary.

ছবি ও কণ্ঠ কৃত্রিম বুদ্ধিমত্তার (AI) সাহায্যে তৈরি। ছবিগুলো কল্পনায় আঁকা।
#বাংলারইতিহাস #সেকালেরগল্প #শ্যাম্পু #সাবান #পুরোনোকলকাতা #গল্পজানলা"""
CY={'s04':0,'s04b':0,'s09b':.35,'s11':.05,'s11b':0,'s17':0,'s17b':0,'s22b':.1,'s26b':0,'s34':0,'s34b':0,'s35':0,'s35c':0,'s38b':0,'s31':.05,'s31b':.05}
for q in sc:
    for h in q['shots']:
        if h['id'] in CY and not h.get('archive'): h['cy']=h['crop_fy']=CY[h['id']]
        if h['id']=='s09b': h['focus']=[.68,.4]
        if h['id']=='s22b': h['zoom']=1.05
ARF=dict(s35b=([.5,.5],[.82,.86],.5),s36=([.5,.5],[.82,.85],.5),s36b=([.5,.5],[.82,.85],.5))
for q in sc:
    for h in q['shots']:
        if h['id'] in ARF: h['focus'],h['zoom'],h['cy']=ARF[h['id']]; h['crop_fy']=.8
        if h['id']=='s39b': h['cy']=.42; h['crop_fy']=.4; h['zoom']=.95; h['focus']=[.5,.42]
ep=dict(title="সাবান-শ্যাম্পুর আগে",title_sub="বাংলা · ১৫০ বছর আগে",series='sekal',format='documentary',lane='history',keyword='সাবান শ্যাম্পুর আগে',
 style="Realistic classical oil painting, warm earthy reds and browns, soft natural light, fine visible brushwork, true-to-life faces and proportions",
 setting="Bengal, India, 1810 to 1930, a documentary about washing before soap and shampoo: village ponds, river ghats, north Calcutta houses and lanes about 1875; one scene in Brighton, England, 1822",
 paint_setting="Everything in the picture belongs to its own time and place, handmade and simple",characters={},voice_cast={},img_dir='tools/longform/saban_shampoo',seed=163,scenes=sc,thumb_art=TH,
 youtube=dict(title=T[0],comment="আপনার ঠাকুমা বা দিদিমা চুলে কী মাখতেন? রিঠে, বেসন, নাকি অন্য কিছু? জিনিসটার নাম লিখে জানান 🌿",
  tags=["সাবান শ্যাম্পুর আগে","১৫০ বছর আগে","সেকালের গল্প","পুরোনো কলকাতা","বাংলার ইতিহাস","শ্যাম্পুর ইতিহাস","সাবানের ইতিহাস","মাথাঘষা","কলাগাছের ছাই","সর্ষের তেল","রিঠা","পুরোনো দিনের কথা","গ্রাম বাংলা","before soap and shampoo","history of shampoo","bengali history","old kolkata","bangla documentary","golpo janla","গল্পজানলা"],description=desc),
 short=dict(scenes=[0,1,2],title="কলকাতায় ছিল শ্যাম্পুর গলি! অথচ শ্যাম্পু তখনও আসেনি 😲"),
 extra_shorts=[dict(scenes=[24,25,26],title="ছাই দিয়ে কাপড় সাদা! ১৫০ বছর আগে কীভাবে হতো? 😲"),dict(scenes=[32,33],title="শ্যাম্পু শব্দটা এসেছে কোন দেশ থেকে? 😲")],prompt_mode='lean')
json.dump(ep,open(R+'episodes/saban_shampoo.json','w'),ensure_ascii=False,indent=1)
v=lambda art,l1,l2,title,pill,w=.52:dict(art=f'tools/longform/saban_shampoo/{art}.jpg',focus=[.5,.5],text_side='left',text_w=w,badge=None,lines=[[l1,'yellow'],[l2,'white']],title=title,text_top=34,pill=pill,pill_w=250)
bl=lambda a,b,c:[dict(t=a,at=[36,30],w=530,h=120,c='yellow'),dict(t=b,at=[36,196],w=440,h=180,c='white'),dict(t=c,at=[36,412],w=300,h=80,c='white',bg='red')]
vb=lambda art,a,b,c,title:dict(art=f'tools/longform/saban_shampoo/{art}.jpg',focus=[.5,.5],badge=None,title=title,blocks=bl(a,b,c))
json.dump(dict(badge='',variants=[vb('t3','চুলে মাখতো','মাটি!','১৫০ বছর আগে',T[0]),vb('t1','শ্যাম্পু নেই,','মাটি!','১৫০ বছর আগে',T[1]),vb('t2','ছাই দিয়ে','কাপড় সাদা!','সাবান ছাড়া',T[2])]),open(R+'episodes/saban_shampoo_thumb.json','w'),ensure_ascii=False,indent=1)
sh=[h for s in sc for h in s['shots']]; print(len(sc),'scenes',len(sh),'shots',sum('p' in h for h in sh),'painted',[len(x) for x in T], sum(len(s['narration_bn']) for s in sc))
ids=[]; 
for h in sh:
    if 'reuse' in h: assert h['reuse'] in ids,h
    ids.append(h['id'])
