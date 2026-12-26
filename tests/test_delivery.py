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


ENTRY = {
	"carrier": "C",
	"applies": "app.applies",
	"is_complete": "app.is_complete",
	"script": "/assets/app/c.js",
}


def test_a_carrier_entry_needs_all_four_keys():
	assert delivery.check_carriers([ENTRY]) == [ENTRY]
	assert delivery.check_carriers(None) == []
	for bad in ({**ENTRY, "script": ""}, {"carrier": "C"}, "app.applies"):
		with pytest.raises(delivery.DeliveryError, match="needs carrier"):
			delivery.check_carriers([bad])


def test_the_first_carrier_whose_rule_applies_opens_its_block():
	other = {**ENTRY, "carrier": "D", "applies": "other.applies"}
	asked = []

	def call(path, rule):
		asked.append(path)
		return rule == "Pickup" and path == "other.applies"

	assert delivery.carrier_for("Pickup", [ENTRY, other], call) == other
	assert delivery.carrier_for("Courier", [ENTRY, other], call) is None
	assert delivery.carrier_for("", [ENTRY, other], call) is None and len(asked) == 4


def test_every_text_of_the_cart_script_is_sent_translated():
	import csv
	import re
	from pathlib import Path

	app = Path(delivery.__file__).parent
	script = (app / "public" / "js" / "shop_delivery.js").read_text(encoding="utf-8")
	assert set(re.findall(r'\bt\(\s*"([^"]+)"', script)) == set(delivery.CART_TEXTS)
	translated = {row[0] for row in csv.reader((app / "translations" / "uk.csv").open(encoding="utf-8"))}
	assert set(delivery.CART_TEXTS) <= translated | STANDARD
	assert not translated & STANDARD


# Texts of the cart script that ERPNext translates: our file must not give them another value
# (tests/integration/test_translations.py).
STANDARD = {"Delivery"}
