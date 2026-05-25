"""
E-08 — Statistics endpoint
"""
import re
import pytest
 
from participium.models.enums import ReportStatus
from tests.e2e.helpers import _make_category, _make_user, _make_report, _add_photo
 
BASE = "/api/v1"
 
pytestmark = pytest.mark.e2e
 
 
def _seed_public_report(db, suffix=""):
    cat = _make_category(db, name=f"Stats Cat{suffix}")
    citizen = _make_user(db, username=f"stats_cit{suffix}", email=f"stats_cit{suffix}@e.com")
    db.commit()
    report = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.RESOLVED)
    _add_photo(db, report.id)
    db.commit()
    return report
 
 
class TestPublicStatistics:
    def test_stats_returns_200(self, client):
        """E-08-a: endpoint accessibile senza autenticazione → 200."""
        assert client.get(f"{BASE}/stats/public").status_code == 200
 
    def test_stats_required_keys_present(self, client):
        """E-08-a: tutte e tre le chiavi obbligatorie sono presenti."""
        data = client.get(f"{BASE}/stats/public").get_json()
        assert "reports_by_category" in data
        assert "trends" in data
        assert "total_reports" in data
 
    def test_stats_types(self, client):
        """E-08-a: tipi corretti — dict, dict, int."""
        data = client.get(f"{BASE}/stats/public").get_json()
        assert isinstance(data["reports_by_category"], dict)
        assert isinstance(data["trends"], dict)
        assert isinstance(data["total_reports"], int)
 
    def test_total_reports_reflects_public_count(self, client, db):
        """E-08-a: total_reports conta solo i report pubblici."""
        _seed_public_report(db, "_tot")
        assert client.get(f"{BASE}/stats/public").get_json()["total_reports"] >= 1
 
    def test_reports_by_category_contains_seeded_category(self, client, db):
        """E-08-a: reports_by_category include la categoria del report seminato."""
        _seed_public_report(db, "_cat")
        data = client.get(f"{BASE}/stats/public").get_json()
        assert "Stats Cat_cat" in data["reports_by_category"]
 
 
class TestStatisticsGranularity:
    def test_default_granularity_is_day(self, client, db):
        """E-08-a: senza parametro le chiavi trends sono nel formato YYYY-MM-DD."""
        _seed_public_report(db, "_day")
        data = client.get(f"{BASE}/stats/public").get_json()
        assert data["trends"], "trends dovrebbe contenere almeno una voce dopo il seed"
        key = next(iter(data["trends"]))
        assert re.match(r"^\d{4}-\d{2}-\d{2}$", key), f"Formato atteso YYYY-MM-DD, ottenuto: {key}"
 
    def test_granularity_week(self, client, db):
        """E-08-b: granularity=week → chiavi trends nel formato YYYY-WNN."""
        _seed_public_report(db, "_week")
        data = client.get(f"{BASE}/stats/public?granularity=week").get_json()
        assert data["trends"], "trends dovrebbe contenere almeno una voce dopo il seed"
        key = next(iter(data["trends"]))
        assert re.match(r"^\d{4}-W\d{2}$", key), f"Formato atteso YYYY-WNN, ottenuto: {key}"
 
    def test_granularity_month(self, client, db):
        """E-08-c: granularity=month → chiavi trends nel formato YYYY-MM."""
        _seed_public_report(db, "_month")
        data = client.get(f"{BASE}/stats/public?granularity=month").get_json()
        assert data["trends"], "trends dovrebbe contenere almeno una voce dopo il seed"
        key = next(iter(data["trends"]))
        assert re.match(r"^\d{4}-\d{2}$", key), f"Formato atteso YYYY-MM, ottenuto: {key}"
 
    def test_invalid_granularity_ignored(self, client):
        """E-08-d: granularity non valida → l'app la ignora e risponde 200 con granularity=day."""
        resp = client.get(f"{BASE}/stats/public?granularity=invalid")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "trends" in data
        assert "total_reports" in data
 
    def test_granularity_day_explicit(self, client, db):
        """E-08-a: granularity=day esplicito → total_reports identico al default."""
        _seed_public_report(db, "_dayx")
        default = client.get(f"{BASE}/stats/public").get_json()
        explicit = client.get(f"{BASE}/stats/public?granularity=day").get_json()
        assert default["total_reports"] == explicit["total_reports"]
 
 
class TestStatisticsEmpty:
    def test_empty_db_returns_zeros(self, client):
        """E-08-a: senza report il total è 0 e le mappe sono vuote."""
        data = client.get(f"{BASE}/stats/public").get_json()
        assert data["total_reports"] == 0
        assert data["reports_by_category"] == {}
        assert data["trends"] == {}