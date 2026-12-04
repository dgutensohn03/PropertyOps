import copy
import pytest
from data_platform.serving import gold_evidence, validate_manifest

def manifest():
    return {"classification":"synthetic demo only", "grain":"property_id + category",
            "source_sha256":"a"*64, "published_at":"2026-12-01T00:00:00+00:00",
            "validated_orders":5, "metrics":[
                {"property_id":"P-01","category":"HVAC","orders":3,"open_orders":2,"urgent_open":1,"total_cost":"12.34"},
                {"property_id":"P-01","category":"Other","orders":1,"open_orders":0,"urgent_open":0,"total_cost":"2.01"},
                {"property_id":"P-02","category":"HVAC","orders":1,"open_orders":1,"urgent_open":1,"total_cost":"0.00"}]}

def test_gold_ranking():
    data = manifest()
    assert gold_evidence(data, "cost")["total"] == 1435
    assert gold_evidence(data, "backlog")["total"] == 3
    assert gold_evidence(data, "urgent")["total"] == 2
    assert gold_evidence(data, "urgent")["properties"][0]["property_id"] == "P-01"

@pytest.mark.parametrize("field,value",[("orders",0),("urgent_open",3),("total_cost","NaN"),("total_cost","1.234")])
def test_bad_metrics(field,value):
    data = manifest()
    data["metrics"][0][field] = value
    with pytest.raises(ValueError):
        validate_manifest(data)

def test_duplicate_grain():
    data = manifest()
    data["metrics"].append(copy.deepcopy(data["metrics"][0]))
    with pytest.raises(ValueError):
        validate_manifest(data)
