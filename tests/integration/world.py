"""A company, customers, addresses, delivery rules and carts for the integration tests (fictional data)."""

import frappe

COMPANY = "SD Test Company"
ITEM = "SD Test Item"
PRICE_LIST = "SD Test Selling"
COURIER = "SD Test Courier"
PICKUP = "SD Test Pickup"
ABROAD = "SD Test Abroad"


def _company():
	if not frappe.db.exists("Company", COMPANY):
		frappe.db.set_value("Currency", "UAH", "enabled", 1)
		frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": COMPANY,
				"abbr": "SDT",
				"default_currency": "UAH",
				"country": "Ukraine",
				"chart_of_accounts": "Standard",
			}
		).insert()


def _rule(label, country, amount, account=None):
	if frappe.db.exists("Shipping Rule", label):
		return
	frappe.get_doc(
		{
			"doctype": "Shipping Rule",
			"label": label,
			"shipping_rule_type": "Selling",
			"calculate_based_on": "Fixed",
			"shipping_amount": amount,
			"company": COMPANY,
			"account": account
			or frappe.db.get_value("Account", {"company": COMPANY, "is_group": 0, "root_type": "Expense"}),
			"cost_center": frappe.db.get_value("Cost Center", {"company": COMPANY, "is_group": 0}),
			"countries": [{"country": country}],
		}
	).insert(ignore_permissions=True)


def build():
	"""Idempotent: the company, a service item on the shop, a UAH price list and three delivery rules."""
	_company()
	if not frappe.db.exists("Item", ITEM):
		frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": ITEM,
				"item_group": frappe.db.get_value("Item Group", {"is_group": 0}),
				"stock_uom": "Nos",
				"is_stock_item": 0,
			}
		).insert(ignore_permissions=True)
	if "webshop" in frappe.get_installed_apps() and not frappe.db.exists("Website Item", {"item_code": ITEM}):
		from webshop.webshop.doctype.website_item.website_item import make_website_item

		make_website_item(frappe.get_doc("Item", ITEM))
	if not frappe.db.exists("Price List", PRICE_LIST):
		frappe.get_doc(
			{
				"doctype": "Price List",
				"price_list_name": PRICE_LIST,
				"currency": "UAH",
				"selling": 1,
				"enabled": 1,
			}
		).insert(ignore_permissions=True)
	expenses = frappe.get_all(
		"Account", filters={"company": COMPANY, "is_group": 0, "root_type": "Expense"}, pluck="name", limit=2
	)
	_rule(COURIER, "Ukraine", 100, expenses[0])
	_rule(PICKUP, "Ukraine", 50, expenses[-1])  # another account: a rule change must not leave the old charge
	_rule(ABROAD, "Poland", 900)
	if "webshop" in frappe.get_installed_apps():
		# The cart settings Webshop applies with a rule: the company and the price list of the item.
		if not frappe.db.exists("Item Price", {"item_code": ITEM, "price_list": PRICE_LIST}):
			frappe.get_doc(
				{"doctype": "Item Price", "item_code": ITEM, "price_list": PRICE_LIST, "price_list_rate": 700}
			).insert(ignore_permissions=True)
		frappe.db.set_single_value("Webshop Settings", {"company": COMPANY, "price_list": PRICE_LIST})


def cart(customer="SD Test Gate", rule=PICKUP):
	"""A draft shop cart made in the Desk (no shop needed), for the server-side gate."""
	build()
	if not frappe.db.exists("Customer", customer):
		frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": customer,
				"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}),
				"territory": frappe.db.get_value("Territory", {"is_group": 0}) or "All Territories",
			}
		).insert(ignore_permissions=True)
	return frappe.get_doc(
		{
			"doctype": "Quotation",
			"quotation_to": "Customer",
			"party_name": customer,
			"company": COMPANY,
			"currency": "UAH",
			"selling_price_list": PRICE_LIST,
			"order_type": "Shopping Cart",
			"shipping_rule": rule,
			"items": [{"item_code": ITEM, "qty": 1, "rate": 700}],
		}
	).insert(ignore_permissions=True)


def buyer(email, customer, rule=COURIER):
	"""A website user whose contact links to `customer`, with a Ukrainian shipping address and a draft cart."""
	build()
	if not frappe.db.exists("User", email):
		frappe.get_doc(
			{"doctype": "User", "email": email, "first_name": customer, "send_welcome_email": 0}
		).insert(ignore_permissions=True)
	frappe.db.set_value("User", email, "user_type", "Website User")
	if not frappe.db.exists("Customer", customer):
		frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": customer,
				"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}),
				"territory": frappe.db.get_value("Territory", {"is_group": 0}) or "All Territories",
			}
		).insert(ignore_permissions=True)
	if not frappe.db.exists("Contact", {"email_id": email}):
		frappe.get_doc(
			{
				"doctype": "Contact",
				"first_name": customer,
				"email_ids": [{"email_id": email, "is_primary": 1}],
				"links": [{"link_doctype": "Customer", "link_name": customer}],
			}
		).insert(ignore_permissions=True)
	address = frappe.db.get_value("Address", {"address_title": customer})
	if not address:
		address = (
			frappe.get_doc(
				{
					"doctype": "Address",
					"address_title": customer,
					"address_type": "Shipping",
					"address_line1": "вул. Вигадана, 1",
					"city": "Вигадане",
					"country": "Ukraine",
					"links": [{"link_doctype": "Customer", "link_name": customer}],
				}
			)
			.insert(ignore_permissions=True)
			.name
		)
	frappe.db.delete("Quotation", {"party_name": customer, "docstatus": 0})
	quotation = frappe.get_doc(
		{
			"doctype": "Quotation",
			"quotation_to": "Customer",
			"party_name": customer,
			"company": COMPANY,
			"currency": "UAH",
			"selling_price_list": PRICE_LIST,
			"order_type": "Shopping Cart",
			"contact_email": email,
			"shipping_address_name": address,
			"customer_address": address,
			"shipping_rule": rule,
			"items": [{"item_code": ITEM, "qty": 1, "rate": 700}],
		}
	).insert(ignore_permissions=True)
	return email, quotation.name
