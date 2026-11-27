from core.categories import CATEGORIES, CATEGORY_ORDER, all_tools, find_tools, get_category, title


def test_category_lookup_by_number_and_slug():
    assert get_category("1") == CATEGORY_ORDER[0]
    assert get_category("14") == "extra"
    assert get_category("Web Applications") == "web_applications"
    assert get_category("99") is None
    assert get_category("nope") is None


def test_titles_are_human_readable():
    assert title("information_gathering") == "Information Gathering"
    assert len(CATEGORY_ORDER) == 14


def test_find_tools_prefers_exact_matches():
    exact = find_tools("nmap")
    assert exact
    assert all(tool.identifier == "nmap" for _, tool in exact)


def test_find_tools_falls_back_to_substring():
    results = find_tools("sql")
    assert any(tool.identifier == "sqlmap" for _, tool in results)


def test_every_tool_has_an_identifier():
    for category, tool in all_tools():
        assert category in CATEGORIES
        assert tool.identifier
        if tool.kind == "apt":
            assert tool.package
        if tool.kind == "git":
            assert tool.url.startswith("https://")
