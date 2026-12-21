def test_incident(evidence):
    assert evidence["actual"] == 750 and evidence["rows"][-1] == ("West", 250, 0, 250)
