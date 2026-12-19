# Changelog

## Unreleased

- The licence is now AGPL-3.0-or-later; releases published before this change stay under MIT.

- Fix from QA: the cart block's texts come translated from the server (a website page has no app translations).

- The buyer chooses the delivery rule in the Webshop cart.
- Carrier apps plug a pickup-point block into the cart with the `shop_delivery_carriers` hook; an incomplete block
  stops the order in the cart and on the server.
