"""Offline scraper checks. Run: python test_scraper.py (also works with pytest)."""
import json
from unittest.mock import Mock, patch

from scraper import FIELDS, flatten, read_places

PLACE = {
    "data": {
        "id": "70000001044715760",
        "name": "FISH mix, кафе",
        "name_ex": {"primary": "FISH mix", "extension": "кафе"},
        "address_name": "улица Толе би, 4Б",
        "adm_div": [{"name": "Алматы", "type": "city"}, {"name": "Медеуский район", "type": "district"}],
        "point": {"lat": 43.255823, "lon": 76.961526},
        "reviews": {"general_rating": 4.8, "general_review_count": 914, "general_review_count_with_stars": 1755},
        "org": {"branch_count": 1},
        "external_content": [{"type": "photo_album", "count": 62}],
        "rubrics": [{"name": "Кафе", "kind": "primary"}, {"name": "Доставка еды", "kind": "additional"}],
        "attribute_groups": [{"attributes": [
            {"name": "Чек 5 000 ₸", "tag": "food_service_avg_price"},
            {"name": "Летняя веранда", "tag": "food_service_infrastructure_patio"},
        ]}],
        "dates": {"created_at": "2020-08-10T01:00:00Z"},
    }
}


def test_flatten_full_record():
    row = flatten(PLACE)
    assert row["name"] == "FISH mix" and row["kind"] == "кафе"
    assert row["district"] == "Медеуский район"
    assert row["rating"] == 4.8 and row["review_count"] == 914
    assert row["avg_bill"] == 5000  # digits survive the non-breaking space
    assert row["photo_count"] == 62
    assert row["primary_rubric"] == "Кафе" and row["rubrics"] == "Кафе;Доставка еды"
    assert "food_service_infrastructure_patio" in row["attributes"]
    assert set(row) | {"page"} == set(FIELDS)


def test_flatten_empty_record_does_not_crash():
    row = flatten({})
    assert row["id"] == "" and row["avg_bill"] == "" and row["photo_count"] == 0


def test_page_timeout_is_a_failure_not_an_empty_result():
    driver = Mock(current_url="https://2gis.kz/almaty/search/cafe")
    driver.execute_script.return_value = None
    with patch("scraper.time.monotonic", side_effect=[0, 0, 2]), patch("scraper.time.sleep"):
        try:
            read_places(driver, timeout=1)
        except TimeoutError:
            pass
        else:
            raise AssertionError("An unloaded page must be retried, not treated as the end of search")


def test_loaded_empty_page_is_the_end_of_search():
    driver = Mock(current_url="https://2gis.kz/almaty/search/cafe")
    driver.execute_script.return_value = "[]"
    assert read_places(driver) == []


def test_loaded_page_returns_records():
    driver = Mock(current_url="https://2gis.kz/almaty/search/cafe")
    driver.execute_script.return_value = json.dumps([PLACE])
    assert read_places(driver) == [PLACE]


if __name__ == "__main__":
    test_flatten_full_record()
    test_flatten_empty_record_does_not_crash()
    test_page_timeout_is_a_failure_not_an_empty_result()
    test_loaded_empty_page_is_the_end_of_search()
    test_loaded_page_returns_records()
    print("ok: 5 offline checks")
