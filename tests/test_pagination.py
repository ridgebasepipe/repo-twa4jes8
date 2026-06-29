from src.utils.pagination import paginate_results


class TestPaginateResults:
    def test_first_page(self):
        items = list(range(50))
        result = paginate_results(items, page=1, per_page=10)
        assert result["items"] == list(range(10))
        assert result["page"] == 1
        assert result["per_page"] == 10
        assert result["total"] == 50
        assert result["total_pages"] == 5

    def test_middle_page(self):
        items = list(range(50))
        result = paginate_results(items, page=3, per_page=10)
        assert result["items"] == list(range(20, 30))

    def test_last_page_partial(self):
        items = list(range(25))
        result = paginate_results(items, page=3, per_page=10)
        assert result["items"] == list(range(20, 25))
        assert result["total_pages"] == 3

    def test_page_below_one_defaults(self):
        items = list(range(10))
        result = paginate_results(items, page=0, per_page=5)
        assert result["page"] == 1

    def test_per_page_below_one_defaults(self):
        items = list(range(10))
        result = paginate_results(items, page=1, per_page=0)
        assert result["per_page"] == 20

    def test_per_page_capped_at_100(self):
        items = list(range(200))
        result = paginate_results(items, page=1, per_page=200)
        assert result["per_page"] == 100
        assert len(result["items"]) == 100

    def test_empty_list(self):
        result = paginate_results([], page=1, per_page=10)
        assert result["items"] == []
        assert result["total"] == 0
        assert result["total_pages"] == 0
