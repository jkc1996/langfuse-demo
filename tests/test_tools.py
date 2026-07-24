import pytest

from app.tools import calculate_priority, lookup_article


def test_lookup_article_normalizes_topic():
    assert "Invoices" in lookup_article("billing")
    assert "reset link" in lookup_article("password reset")


def test_lookup_article_lists_topics_for_unknown_value():
    result = lookup_article("unknown")
    assert "No exact article" in result
    assert "api-key" in result


def test_lookup_article_can_generate_controlled_error():
    with pytest.raises(RuntimeError, match="Intentional"):
        lookup_article("simulate-error")


@pytest.mark.parametrize(
    ("impact", "blocked", "security_related", "expected"),
    [
        ("all-users", True, False, "P0"),
        ("one-user", False, True, "P0"),
        ("all-users", False, False, "P1"),
        ("team", True, False, "P1"),
        ("one-user", True, False, "P2"),
        ("one-user", False, False, "P3"),
    ],
)
def test_priority_policy(impact, blocked, security_related, expected):
    assert calculate_priority(impact, blocked, security_related).startswith(expected)
