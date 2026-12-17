from bvg.tts import normalise_for_tts, number_to_bengali


def test_numbers():
    assert number_to_bengali(7) == "সাত"
    assert number_to_bengali(250) == "দুইশো পঞ্চাশ"
    assert number_to_bengali(1857) == "আঠারোশো সাতান্ন"
    assert number_to_bengali(12000) == "বারো হাজার"


def test_normalise():
    assert normalise_for_tts("১৮৫৭ সালে — সিপাহি") == "আঠারোশো সাতান্ন সালে; সিপাহি"
    assert normalise_for_tts("উঠল—যেন “কেউ”") == "উঠল; যেন কেউ"
