# Titles and thumbnails for "how they lived without X" documentaries (24 Dec 2026)

**Sources.** YouTube Data API on 24 Dec: lane `ice` (12 searches in Bengali, Hindi and English) and lane `peers` (best against worst
uploads inside eight channels), thumbnail sheets looked at. Run again: packaging-research.yml, inputs `ice` and `peers`.

**Limits.** Views only: no other channel's click-through is public, so nothing here proves that a thumbnail caused the views.
Small samples; videos under 5 days old left out of `peers`.

## Findings
1. **The strongest format is date + missing thing + "so what did they do?".** 1920 की ठंड / रजाई नहीं थी / तो क्या करते थे?:
   16.5M in 32 days (36k subscribers, channel median 3,975), 6.65M and 4.2M on two other channels.
2. **It does not carry by itself.** The same quilt idea in Bengali got 6,880; "Life in India 1876" got 5.55M on one channel and 3,881
   on another with the same title. Topic, timing and channel matter at least as much.
3. **Style does not separate best from worst.** সেকালনামা uses one drawing style and layout for 1.26M and for 1,829 views.
4. **What the winners share: one impossible or concrete fact stated outright.** কথার শিকড় (3,300 subscribers): "মাঠে বরফ চাষ হতো!"
   239k, "ঘণ্টা শুনেই ডাকাত পালাত!" 232k. Its worst are vague: "মিথ্যে গল্প!" 5k, "ছানার আগে কী ছিল?" 5k.
5. **Whole-history titles lose** (complete history of X, Plassey, Netaji: 86-2,000), except on channels already large in them.
6. Text on the winners is 3-9 words, yellow or white on dark, often a red strip; the object is large and understood without reading.

## Applied to borofer_jahaj
- Thumbnail: কলকাতায় আমেরিকার বরফ! + strip ১৮৩৩ সাল, জাহাজে চার মাস (was the vaguer বরফ ছুঁয়ে হাত পুড়লো?).
- Title: the missing thing, the year, the place, then two real questions the video answers. It does not repeat the thumbnail's words.

## Old kitchens and lost dishes (lane `kitchen`, 24 Dec 2026)
- Hindi: "100 साल पहले लोग खाना कैसे बनाते थे" 3.32M (19x its channel's average); "100 साल पहले की रसोई, बिना गैस और फ्रिज के" 413k in 13 days.
- Bengali: "বাঙালির পাত থেকে হারিয়ে গেল যেসব খাবার" 1.43M and 1.37M, 319k for the 1990s version; but 15k and 10k for copies.
  Zamindar feast 596k. "Kitchen 200 years ago" 64k. A video on ধোঁকা itself: about 27k, so it is a scene, never the title.
- Thumbnails: a woman or grandmother at a clay oven with a real flame, a loaded banana leaf along the bottom, "১০০ বছর" + one noun,
  yellow and white on dark, sometimes one red label. Full colour and sepia both win; Bengali food hits are all full colour.
- Applied to purono_rannaghar: food history of an ordinary family, no zamindar (owner, 24 Dec: one clear topic per video).

## Thumbnails looked at large (36 hits and weak ones, plus the ice videos; 24 Dec 2026, ice thumbnail redone)
- The hits show **people doing the impossible thing**: a family asleep under straw (16.5M, 6.65M, 1.46M), a man holding glowing ice (239k),
  men eating round a cauldron (337k). Ours had a man standing apart from a tall glowing slab that read as a glass door.
- Bright full scene, not a dark empty text side. Year or "100 years ago" first, then one fact or question; 3-6 words; one red label.
- Copies of a winning layout fail (1.37M against 10k; 5.55M against 3.9k), so take the principle and use our own scene.
- Applied: a porter carrying the ice on his head, ship behind. Labels: ১৮৩৩ সালের কলকাতা + আমেরিকার বরফ!
- `thumbnail.py` "blocks" places words around a full scene.
