from foss_shop_delivery import hooks


def test_the_app_needs_erpnext_and_not_the_shop():
	assert hooks.required_apps == ["erpnext"]
	assert hooks.update_website_context == ["foss_shop_delivery.cart.update_website_context"]
	assert hooks.doc_events == {
		"Quotation": {"before_submit": "foss_shop_delivery.cart.before_quotation_submit"}
	}


def test_the_translations_have_two_columns():
	import csv
	from pathlib import Path

	path = Path(hooks.__file__).parent / "translations" / "uk.csv"
	rows = list(csv.reader(path.open(encoding="utf-8")))
	assert rows and all(len(row) == 2 and row[0] and row[1] for row in rows)
