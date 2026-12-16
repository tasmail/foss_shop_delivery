# Changelog

## Unreleased

- The buyer chooses the delivery rule in the Webshop cart.
- Carrier apps plug a pickup-point block into the cart with the `shop_delivery_carriers` hook; an incomplete block
  stops the order in the cart and on the server.
