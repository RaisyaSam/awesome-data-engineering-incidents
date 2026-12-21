def test_incident(evidence):
    assert evidence["rows"][0] == (0, 9000, 7.2)
    assert sum(r[1] for r in evidence["rows"]) == 10000
