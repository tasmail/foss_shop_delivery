app_name = "foss_shop_delivery"
app_title = "Shop Delivery"
app_publisher = "Andrii Tkachenko"
app_description = (
	"Shop Delivery: the buyer's choice of delivery in the Webshop cart, with carrier pickup points"
)
app_email = "foss@foss.ua"
app_license = "AGPL-3.0-or-later"

required_apps = ["erpnext"]

# The delivery block of the Webshop cart: its script and the carriers' scripts on the cart page only (nothing happens
# without the shop).
update_website_context = ["foss_shop_delivery.cart.update_website_context"]

# The server-side gate: a cart whose rule needs a carrier's pickup point is placed only with that block complete.
doc_events = {"Quotation": {"before_submit": "foss_shop_delivery.cart.before_quotation_submit"}}

# A carrier app plugs its pickup-point block into the cart with one hook in its own `hooks.py`:
# shop_delivery_carriers = [
# 	{
# 		"carrier": "Carrier name",
# 		"applies": "carrier_app.cart.applies",  # (shipping_rule) -> bool
# 		"is_complete": "carrier_app.cart.is_complete",  # (quotation) -> bool
# 		"script": "/assets/carrier_app/js/carrier_cart.js",
# 	}
# ]
