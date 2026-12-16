# foss_shop_delivery

Shop Delivery («Доставка в магазині») is a Frappe/ERPNext v15 app for the Webshop cart: the buyer chooses how the order
is delivered.

## What it does

- **Delivery choice in the cart.** The cart shows the delivery rules (Shipping Rules) the shop offers for the buyer's
  shipping address, and the buyer picks one; the delivery charge follows the chosen rule. Stock Webshop applies the
  first fitting rule and shows no choice.

## Requirements

- Frappe and ERPNext version 15. Webshop version 15 is optional: without it the app installs and does nothing.

## Setup

1. Install the app on the site.
2. Make a Shipping Rule (type Selling, enabled) for each delivery and list the countries it serves: the cart offers every
   such rule whose countries include the country of the buyer's shipping address.

## Security

- Every cart method is for signed-in users only; a guest gets "403 Forbidden".
- The one write takes no document name: it changes only the delivery rule of the signed-in user's own draft cart, and
  only to a rule the shop offers for that cart.

## Licence

MIT, see `LICENSE`. Copyright FOSS-On-Line.
