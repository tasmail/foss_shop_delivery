import pytest

from foss_shop_delivery import delivery


def test_the_choices_keep_the_shop_order_and_fall_back_to_the_name():
	assert delivery.rule_choices(["B", "A"], {"A": "Courier"}) == [
		{"value": "B", "label": "B"},
		{"value": "A", "label": "Courier"},
	]


def test_only_an_offered_rule_is_accepted():
	assert delivery.check_rule("A", ["A", "B"]) == "A"
	for rule in ("C", "", None):
		with pytest.raises(delivery.DeliveryError, match="not available"):
			delivery.check_rule(rule, ["A", "B"])
