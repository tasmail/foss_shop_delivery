"""The delivery block of the Webshop cart. Every method is for signed-in users only (no `allow_guest`): Frappe answers a
guest with 403. The one write takes no document name: it acts on the session user's own cart."""

import frappe
from frappe import _

from foss_shop_delivery import delivery

SCRIPT = "/assets/foss_shop_delivery/js/shop_delivery.js"


def shop_installed():
	return "webshop" in frappe.get_installed_apps()


def update_website_context(context):
	"""Load the cart script on the cart page only, while the shop is installed."""
	if getattr(frappe.local, "path", None) != "cart" or not shop_installed():
		return None
	return {"web_include_js": [*(context.get("web_include_js") or []), SCRIPT]}


def _shop():
	"""Webshop's cart module; every Webshop import stays behind the installed check."""
	if not shop_installed():
		frappe.throw(_("The online shop is not installed."))
	from webshop.webshop.shopping_cart import cart

	return cart


def _state(quotation, shop):
	names = shop.get_shipping_rules(quotation)
	labels = dict(
		frappe.get_all(
			"Shipping Rule", filters={"name": ["in", names]}, fields=["name", "label"], as_list=True
		)
		if names
		else []
	)
	return {"rules": delivery.rule_choices(names, labels), "rule": quotation.shipping_rule or ""}


@frappe.whitelist(methods=["GET"])
def get_delivery():
	"""The delivery choices of the session user's cart and the chosen one."""
	shop = _shop()
	return _state(shop._get_cart_quotation(), shop)


@frappe.whitelist(methods=["POST"])
def set_delivery(rule):
	"""The one write: the delivery rule of the session user's own draft cart, only one the shop offers for it."""
	shop = _shop()
	quotation = shop._get_cart_quotation()
	if quotation.docstatus != 0:
		frappe.throw(_("This cart is already placed."))
	try:
		delivery.check_rule(rule, shop.get_shipping_rules(quotation))
	except delivery.DeliveryError as error:
		frappe.throw(_(error.message))
	# What Webshop does when it picks the rule itself: apply the rule's charge and the totals.
	quotation.shipping_rule = rule
	quotation.flags.ignore_permissions = True
	with shop.system_permissions():
		quotation.run_method("apply_shipping_rule")
		quotation.run_method("calculate_taxes_and_totals")
		quotation.save()
	return _state(quotation, shop)
