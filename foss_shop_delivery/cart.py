"""The delivery block of the Webshop cart. Every method is for signed-in users only (no `allow_guest`): Frappe answers a
guest with 403. The one write takes no document name: it acts on the session user's own cart."""

import frappe
from frappe import _

from foss_shop_delivery import delivery

SCRIPT = "/assets/foss_shop_delivery/js/shop_delivery.js"


def shop_installed():
	return "webshop" in frappe.get_installed_apps()


def carriers():
	"""The pickup-point blocks the installed carrier apps register with the `shop_delivery_carriers` hook."""
	try:
		return delivery.check_carriers(frappe.get_hooks("shop_delivery_carriers"))
	except delivery.DeliveryError as error:
		frappe.throw(error.message)


def _call(path, *args):
	return frappe.get_attr(path)(*args)


def carrier_for(rule):
	return delivery.carrier_for(rule, carriers(), _call)


def update_website_context(context):
	"""Load the cart script, then the carriers' scripts, on the cart page only, while the shop is installed."""
	if getattr(frappe.local, "path", None) != "cart" or not shop_installed():
		return None
	scripts = [*(context.get("web_include_js") or []), SCRIPT]
	scripts += [entry["script"] for entry in carriers() if entry["script"] not in scripts]
	return {"web_include_js": scripts}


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
	entry = carrier_for(quotation.shipping_rule)
	return {
		"rules": delivery.rule_choices(names, labels),
		"rule": quotation.shipping_rule or "",
		# The carrier whose pickup-point block the rule opens, and whether that block is complete.
		"carrier": entry["carrier"] if entry else "",
		"complete": bool(_call(entry["is_complete"], quotation)) if entry else True,
	}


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


def before_quotation_submit(doc, method=None):
	"""The server-side gate: a shop cart whose rule needs a carrier's pickup point is placed only with that carrier's
	block complete (both `place_order` and `request_for_quotation` submit the cart)."""
	if doc.order_type != "Shopping Cart":
		return
	entry = carrier_for(doc.shipping_rule)
	if entry and not _call(entry["is_complete"], doc):
		frappe.throw(
			_("Complete the delivery details ({0}) before placing the order.").format(_(entry["carrier"]))
		)
