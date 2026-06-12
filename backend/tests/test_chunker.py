from app.services.chunker import TextChunker


def test_split_text_returns_empty_list_for_blank_text():
    assert TextChunker().split_text("") == []
    assert TextChunker().split_text("   ") == []


def test_split_text_keeps_single_sentence_in_one_chunk():
    chunks = TextChunker(chunk_size=100).split_text("Tek cumle.")

    assert len(chunks) == 1
    assert chunks[0]["content"] == "Tek cumle."
    assert chunks[0]["char_count"] == len("Tek cumle.")


def test_split_text_splits_long_text_and_sets_metadata():
    text = "Birinci cumle. Ikinci cumle. Ucuncu cumle. Dorduncu cumle."
    chunks = TextChunker(chunk_size=28, chunk_overlap=0).split_text(text)

    assert len(chunks) > 1
    assert [chunk["index"] for chunk in chunks] == list(range(len(chunks)))
    assert all(chunk["char_count"] == len(chunk["content"]) for chunk in chunks)


def test_split_text_applies_overlap_as_character_budget():
    text = "Alpha beta. Gamma delta. Epsilon zeta. Eta theta."
    chunks = TextChunker(chunk_size=28, chunk_overlap=13).split_text(text)

    assert len(chunks) >= 2
    assert chunks[0]["content"].endswith("Gamma delta.")
    assert chunks[1]["content"].startswith("Gamma delta.")
    assert not chunks[1]["content"].startswith("Alpha beta.")
