def test_incident(evidence):
    assert [row[0] for row in evidence["rows"]] == [42]
