def test_incident(evidence):
    assert len(evidence["rows"]) == 9 and [r[0].day for r in evidence["rows"]] == list(range(2, 11))
