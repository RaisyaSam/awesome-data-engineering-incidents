def test_incident(evidence):
    assert evidence["expected"] == evidence["actual"] == 4
    assert evidence["rows"] == [(12, 0, -2100), (13, 2, 2100)]
