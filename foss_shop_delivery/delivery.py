"""The delivery choice of the shop cart. No Frappe here."""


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
