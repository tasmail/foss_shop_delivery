# QA checks

On a QA site with ERPNext and Webshop version 15 and this app. Steps marked **key** need nothing but the site.

## 1. Delivery choice

1. Two selling Shipping Rules for Ukraine (different charges, different accounts) and one for another country. Sign in as a
   test customer with a Ukrainian shipping address, add an item, open the cart: the "Delivery" block above the order
   summary lists the two Ukrainian rules (1280 and 375 px wide, Ukrainian and English; the block's texts are in the
   site's language).
2. **key**: choose the other rule: the page reloads with its charge in the totals (the old charge is gone); the order is
   placed with that rule.
3. `curl -s -o /dev/null -w '%{http_code}' -X POST <site>/api/method/foss_shop_delivery.cart.set_delivery` without a
   session answers 403.

## 2. Carrier block (with a carrier app installed, for example Nova Poshta Delivery)

1. Choose the carrier's rule: its block opens under the choice; "Place order" stays disabled until the block is saved
   complete. Change the block without saving: "Place order" is disabled again.
2. **key**: with the block incomplete, place the order through the browser console
   (`frappe.call("webshop.webshop.shopping_cart.cart.place_order")`): the server refuses it.
3. Choose another rule: the block hides and the order can be placed.
