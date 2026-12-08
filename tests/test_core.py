from datetime import datetime

from app.services.booking import BookingDraft, merge
from app.services.chunking import ChunkStrategy, chunk_text

NOW = datetime(2026, 12, 8, 10, 0)


def test_fixed_chunks_overlap() -> None:
    chunks = chunk_text("abcdefghij", ChunkStrategy.FIXED, size=4, overlap=2)
    assert chunks == ["abcd", "cdef", "efgh", "ghij"]


def test_sentence_chunks_keep_sentences_whole() -> None:
    chunks = chunk_text("One two. Three four. Five six.", ChunkStrategy.SENTENCE, size=20, overlap=0)
    assert chunks == ["One two. Three four.", "Five six."]


def test_invented_email_is_ignored() -> None:
    draft, _ = merge(BookingDraft(), {"email": "made@up.com"}, "book me an interview", NOW)
    assert draft.email is None


def test_past_slot_is_rejected() -> None:
    draft, errors = merge(BookingDraft(), {"date": "2026-12-01", "time": "09:00"}, "1 Dec 9am", NOW)
    assert draft.date is None and errors
