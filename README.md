# foss_shop_delivery

Shop Delivery («Доставка в магазині») is a Frappe/ERPNext v15 and v16 app for the Webshop cart: the buyer chooses how the order
is delivered.

## What it does

- **Delivery choice in the cart.** The cart shows the delivery rules (Shipping Rules) the shop offers for the buyer's
  shipping address, and the buyer picks one; the delivery charge follows the chosen rule. Stock Webshop applies the
  first fitting rule and shows no choice.
- **Carrier pickup points.** When the chosen rule needs a pickup point of a carrier (a branch, a parcel locker), the
  carrier's block opens under the choice, and the order cannot be placed until that block is complete: "Place order"
  is disabled in the cart, and the server refuses the order as well. Carrier apps plug in with one hook (below).

## For carrier apps

A carrier app registers its block in its own `hooks.py`:

```python
shop_delivery_carriers = [
	{
		"carrier": "Carrier name",
		"applies": "carrier_app.cart.applies",  # (shipping_rule) -> bool: the rule needs this carrier's block
		"is_complete": "carrier_app.cart.is_complete",  # (quotation) -> bool: the cart's block is complete
		"script": "/assets/carrier_app/js/carrier_cart.js",
	}
]
```

The script is loaded on the cart page after this app's script. It listens to `shop_delivery:rule` on `document`
(`{rule, carrier, $slot}`), shows its block in `$slot` when `carrier` is its own, and triggers
`shop_delivery:complete` with `true` or `false` when its block becomes complete or has unsaved changes. Its own methods
write only its own fields of the signed-in user's cart.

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
- The gate is on the server: a shop cart whose rule needs a carrier's block is refused on submit until the block is
  complete, whichever way the order is placed.

## Licence

Copyright (c) 2026 Andrii Tkachenko. Licensed under the GNU AGPL-3.0-or-later; versions released before this change remain available under the MIT licence they were published with. See `LICENSE`.
