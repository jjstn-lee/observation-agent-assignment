from preprocess.preprocess import pack_into_batches, _thread_chars


def _thread(chars):
    """Build a minimal slimmed thread whose body is `chars` characters long."""
    return {
        "email_count": 1,
        "normalized_subject": "x",
        "thread_id": "00000000",
        "emails": [{"body": "x" * chars}],
    }


def test_single_thread_under_target():
    batches = pack_into_batches([_thread(50)], target=200)
    assert len(batches) == 1
    assert _thread_chars(batches[0][0]) == 50


def test_threads_fill_one_batch():
    threads = [_thread(60), _thread(60), _thread(60)]
    batches = pack_into_batches(threads, target=200)
    assert len(batches) == 1


def test_overflow_creates_second_batch():
    threads = [_thread(100), _thread(100), _thread(100)]
    batches = pack_into_batches(threads, target=200)
    assert len(batches) == 2
    assert sum(_thread_chars(t) for t in batches[0]) == 200
    assert sum(_thread_chars(t) for t in batches[1]) == 100


def test_oversized_single_thread_gets_own_batch():
    threads = [_thread(300), _thread(50), _thread(50)]
    batches = pack_into_batches(threads, target=200)
    # 300-char thread sorted first, gets its own batch
    assert _thread_chars(batches[0][0]) == 300
    assert len(batches[0]) == 1


def test_largest_first_packing():
    threads = [_thread(10), _thread(10), _thread(190)]
    batches = pack_into_batches(threads, target=200)
    # 190 goes first, then one 10 fits (190+10=200), then another 10 spills
    assert len(batches) == 2
    assert sum(_thread_chars(t) for t in batches[0]) == 200


def test_empty_input():
    batches = pack_into_batches([], target=200)
    assert batches == []
