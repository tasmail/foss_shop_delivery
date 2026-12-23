import importlib

import frappe
import pytest

from foss_shop_delivery import cart
from tests.integration import fake_carrier, world
from tests.integration.conftest import shop


def test_a_guest_is_refused_every_cart_method():
	frappe.set_user("Guest")
	for method in ("get_delivery", "set_delivery"):
		with pytest.raises(frappe.PermissionError):
			frappe.is_whitelisted(getattr(cart, method))


def test_the_script_is_added_on_the_cart_page_of_a_shop_only():
	frappe.local.path = "cart"
	answer = cart.update_website_context({"web_include_js": ["a.js"]})
	if cart.shop_installed():
		assert answer == {"web_include_js": ["a.js", cart.SCRIPT]}
	else:
		assert answer is None
		with pytest.raises(frappe.ValidationError, match="not installed"):
			cart.get_delivery()
	frappe.local.path = "orders"
	assert cart.update_website_context({"web_include_js": ["a.js"]}) is None


def test_the_buyer_chooses_a_delivery_of_their_own_cart_only():
	shop()
	alice, alice_cart = world.buyer("sd-alice@example.com", "SD Test Alice")
	_, bob_cart = world.buyer("sd-bob@example.com", "SD Test Bob")
	frappe.set_user(alice)
	state = cart.get_delivery()
	assert state["rule"] == world.COURIER
	assert {r["value"] for r in state["rules"]} == {world.COURIER, world.PICKUP}  # not the rule for Poland
	# a website page has no app translations: they come with the block
	lang, frappe.local.lang = frappe.local.lang, "uk"
	try:
		assert cart.get_delivery()["messages"] == {
			"Delivery": "Доставка",
			"Choose delivery": "Оберіть доставку",
		}
	finally:
		frappe.local.lang = lang
	assert cart.set_delivery(world.PICKUP)["rule"] == world.PICKUP
	frappe.set_user("Administrator")
	mine = frappe.get_doc("Quotation", alice_cart)
	assert mine.shipping_rule == world.PICKUP and mine.grand_total == 750  # the courier's charge is gone
	# only the charge of the new rule (ERPNext 16 also keeps rows of its own for the accounts of its item tax maps)
	assert [t.tax_amount for t in mine.taxes if not t.get("set_by_item_tax_template")] == [50]
	assert frappe.db.get_value("Quotation", bob_cart, "shipping_rule") == world.COURIER


def test_a_delivery_the_shop_does_not_offer_is_refused():
	shop()
	alice, alice_cart = world.buyer("sd-alice@example.com", "SD Test Alice")
	frappe.set_user(alice)
	for rule in (world.ABROAD, "", "Something else"):
		with pytest.raises(frappe.ValidationError, match="not available"):
			cart.set_delivery(rule)
	frappe.set_user("Administrator")
	assert frappe.db.get_value("Quotation", alice_cart, "shipping_rule") == world.COURIER


@pytest.fixture
def carrier(monkeypatch):
	"""The fake carrier registered as if its app had the `shop_delivery_carriers` hook (`frappe.get_attr` resolves only
	installed apps, so its functions are imported directly)."""

	def call(path, *args):
		module, name = path.rsplit(".", 1)
		return getattr(importlib.import_module(module), name)(*args)

	monkeypatch.setattr(cart, "carriers", lambda: [fake_carrier.ENTRY])
	monkeypatch.setattr(cart, "_call", call)
	fake_carrier.COMPLETE["value"] = False
	return fake_carrier


def test_no_carrier_app_registers_by_default():
	assert cart.carriers() == []


def test_a_rule_that_needs_a_pickup_point_opens_its_carrier(carrier):
	frappe.local.path = "cart"
	if cart.shop_installed():
		assert cart.update_website_context({})["web_include_js"] == [cart.SCRIPT, carrier.ENTRY["script"]]
	assert cart.carrier_for(world.PICKUP) == carrier.ENTRY
	assert cart.carrier_for(world.COURIER) is None and cart.carrier_for("") is None
	shop()
	alice, _ = world.buyer("sd-alice@example.com", "SD Test Alice", rule=world.PICKUP)
	frappe.set_user(alice)
	assert cart.get_delivery() | {"rules": [], "messages": {}} == {
		"messages": {},
		"rules": [],
		"rule": world.PICKUP,
		"carrier": "SD Test Carrier",
		"complete": False,
	}
	carrier.COMPLETE["value"] = True
	assert cart.get_delivery()["complete"] is True
	assert cart.set_delivery(world.COURIER)["carrier"] == ""


def test_the_gate_refuses_a_cart_whose_carrier_block_is_incomplete(carrier):
	quotation = world.cart(rule=world.PICKUP)
	with pytest.raises(frappe.ValidationError, match="SD Test Carrier"):
		quotation.submit()
	carrier.COMPLETE["value"] = True
	quotation.reload()
	quotation.submit()
	assert quotation.docstatus == 1


def test_the_gate_lets_other_carts_through(carrier):
	world.cart(rule=world.COURIER).submit()
	desk = world.cart(rule=world.PICKUP)
	desk.order_type = "Sales"
	desk.save()
	desk.submit()
	assert desk.docstatus == 1
