def test_incident(evidence):
    assert evidence["actual"] == 0 and evidence["rows"][0] == ("BOOKED", 2, 0)
