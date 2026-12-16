// The delivery block of the shop cart: the buyer chooses one of the delivery rules the shop offers for the cart; the
// page reloads with the new delivery charge. The server checks the choice again.
$(() => {
	if (!document.querySelector(".cart-container")) return;
	const M = "foss_shop_delivery.cart.";
	const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
	const t = (s) => (window.__ ? __(s) : s);

	const $card = $(`
		<div class="mb-3 frappe-card p-5 shop-delivery" style="display: none">
			<h6 class="mb-3">${t("Delivery")}</h6>
			<select class="form-control shop-delivery-rule"></select>
		</div>`);

	function render(state) {
		const $host = $(".cart-payment-addresses");
		if (!$host.length) return;
		if (!$.contains(document, $card[0])) $host.prepend($card);
		const rules = state.rules || [];
		$card.toggle(rules.length > 0);
		const $select = $card.find(".shop-delivery-rule").empty();
		if (!state.rule) $select.append(`<option value="">${esc(t("Choose delivery"))}</option>`);
		rules.forEach((r) => $select.append(`<option value="${esc(r.value)}">${esc(r.label)}</option>`));
		$select.val(state.rule || "");
	}

	$card.on("change", ".shop-delivery-rule", function () {
		const rule = $(this).val();
		if (!rule) return;
		frappe
			.call({ method: M + "set_delivery", args: { rule }, freeze: true })
			.then((r) => !r.exc && window.location.reload());
	});

	frappe.call({ method: M + "get_delivery", type: "GET" }).then((r) => render(r.message || {}));
});
