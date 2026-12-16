import frappe
import pytest

from foss_shop_delivery import cart
from tests.integration import world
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
	assert cart.set_delivery(world.PICKUP)["rule"] == world.PICKUP
	frappe.set_user("Administrator")
	mine = frappe.get_doc("Quotation", alice_cart)
	assert mine.shipping_rule == world.PICKUP and mine.grand_total == 750  # the courier's charge is gone
	assert [t.tax_amount for t in mine.taxes] == [50]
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
