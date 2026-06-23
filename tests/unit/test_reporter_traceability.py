from src.recon.reporter import generate_break_id


def test_generate_break_id_stability():
    id1 = generate_break_id('EJ_vs_Switch', 'tx-1001', '2026-06-22')
    id2 = generate_break_id('EJ_vs_Switch', 'tx-1001', '2026-06-22')
    assert id1 == id2

    # Different run_date changes id
    id3 = generate_break_id('EJ_vs_Switch', 'tx-1001', '2026-06-23')
    assert id3 != id1
