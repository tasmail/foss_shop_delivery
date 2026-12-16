app_name = "foss_shop_delivery"
app_title = "Shop Delivery"
app_publisher = "FOSS-On-Line"
app_description = (
	"Shop Delivery: the buyer's choice of delivery in the Webshop cart, with carrier pickup points"
)
app_email = "foss@foss.ua"
app_license = "mit"

required_apps = ["erpnext"]

# The delivery block of the Webshop cart: its script on the cart page only (nothing happens without the shop).
update_website_context = ["foss_shop_delivery.cart.update_website_context"]
