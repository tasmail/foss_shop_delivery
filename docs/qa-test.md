# QA checks

On a QA site with ERPNext and Webshop version 15 and this app. Steps marked **key** need nothing but the site.

## 1. Delivery choice

1. Two selling Shipping Rules for Ukraine (different charges, different accounts) and one for another country. Sign in as a
   test customer with a Ukrainian shipping address, add an item, open the cart: the "Delivery" block above the order
   summary lists the two Ukrainian rules (1280 and 375 px wide, Ukrainian and English).
2. **key**: choose the other rule: the page reloads with its charge in the totals (the old charge is gone); the order is
   placed with that rule.
3. `curl -s -o /dev/null -w '%{http_code}' -X POST <site>/api/method/foss_shop_delivery.cart.set_delivery` without a
   session answers 403.
