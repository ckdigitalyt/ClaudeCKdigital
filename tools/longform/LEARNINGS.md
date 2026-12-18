# Learnings (appended by reviews)

- 2026-12-18: baseline 1 subscriber, 8 views. Ghost stories (মেছো ভূত, স্কন্দকাটা) chosen as lead series; thumbnails show the ghost itself with a spoken line.
- 2026-12-18: queue reordered to lead with ghost stories (2:1) — prior from market demand (Bengali horror audio is the largest story niche); verify with data by 2027-01-08.
- 2026-12-18: competitor research (Moner Bhoot, ROOTS বাংলা, হারানো পথ, কথার শিকড়; see PLAYBOOK). Changes from it,
  applied to new videos only: brighter thumbnail grade (ours mean luma 53 vs 71-129), art shows the countable
  impossibility, season-matched everyday-family settings for ghost titles, "how they lived without X" curiosity
  for sekal titles, scene sound beds + story sound effects, nightly competitor watch (reports/competitors.md).

## 2026-12-18 — ElevenLabs cast (test, not yet in production)
- Cast in tools/longform/cast.json: NARRATOR Subhajit (library), MOTHER Madhusmita, TEEN_GIRL Swati S, YOUNG_WOMAN
  Girija, YOUNG_MAN Dipankar, BOY Indrani K (animated female voice: ElevenLabs blocks designing child voices),
  GRANDMOTHER / GRANDFATHER / FATHER / GHOST designed (Voice Design, Kolkata accent). Owner: West Bengal voices only.
- kanabhulo voiced in full with the cast: 9:00, 5.4k credits, ASR CER mean 7.7% (Maya 8.9%), no skipped words.
- Speaker turns are voiced in one call each (smoother than sentence by sentence). Engine "eleven" in bvg/tts.py;
  enable by putting it first in config.yaml tts.engines once the owner approves the sound.
- The API key has no user_read permission: credit use can't be read over the API; ~5.4k credits per episode.

## 2026-12-18 — Titles: era first, Bengali only
- Moner Bhoot's top 12 (0.5-2.2M views each) open with the era and an everyday moment ("৯০-এর দশকে শীতের ছুটিতে
  মামার বাড়ি… এক লেপে পাঁচজন, পা ছ'জোড়া 😨"); কথার শিকড় / হারানো পথ open with the year ("১৯৩৬ সালে…", "২০০ বছর আগে…").
- Retitled the 3 public long videos to that shape; removed the English localisation on mechho_bhoot (English-UI
  viewers were shown the English title); fixed স্কন্দকাটা -> স্কন্ধকাটা. Queued episodes retitled the same way.
- Series label is now the ghost's name ("কানাভুলো | Bhuter Golpo") or "সেকালের গল্প", leaving room for the hook.
