"""The delivery choice of the shop cart. No Frappe here."""

# Every text of the cart script (`public/js/shop_delivery.js`): a website page does not carry the app's translations, so
# `get_delivery` sends them translated.
CART_TEXTS = ("Delivery", "Choose delivery")


class DeliveryError(Exception):
	def __init__(self, message):
		super().__init__(message)
		self.message = message


def rule_choices(names, labels):
	"""The delivery rules Webshop offers for the cart as choices, in Webshop's order; a rule without a label shows its
	name."""
	return [{"value": name, "label": labels.get(name) or name} for name in names]


def check_rule(rule, allowed):
	"""The buyer may choose only a rule the shop offers for this cart."""
	if not rule or rule not in allowed:
		raise DeliveryError("This delivery is not available for your cart.")
	return rule


CARRIER_KEYS = ("carrier", "applies", "is_complete", "script")


def check_carriers(entries):
	"""The `shop_delivery_carriers` hook of the carrier apps: each entry names the carrier, a function `(rule) -> bool`
	telling whether a Shipping Rule needs its pickup-point block, a function `(quotation) -> bool` telling whether the
	cart's block is complete, and the block's script."""
	entries = list(entries or [])
	for entry in entries:
		if not isinstance(entry, dict) or not all(
			isinstance(entry.get(key), str) and entry[key] for key in CARRIER_KEYS
		):
			raise DeliveryError(
				"A shop_delivery_carriers entry needs carrier, applies, is_complete and script."
			)
	return entries


def carrier_for(rule, carriers, call):
	"""The carrier whose block the rule opens: the first whose `applies(rule)` is true, or None."""
	if not rule:
		return None
	return next((entry for entry in carriers if call(entry["applies"], rule)), None)
