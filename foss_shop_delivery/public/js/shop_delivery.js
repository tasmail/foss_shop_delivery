// The delivery block of the shop cart: the buyer chooses one of the delivery rules the shop offers for the cart; the
// page reloads with the new delivery charge. The server checks the choice again.
//
// A carrier app's script plugs its pickup-point block in with two events on `document`:
// - it listens to `shop_delivery:rule` ({ rule, carrier, $slot }) and shows its block in `$slot` when `carrier` is its own;
// - it triggers `shop_delivery:complete` (true or false) whenever its block becomes complete or changes unsaved.
// While the carrier's block is not complete, "Place order" is disabled; the server refuses the order as well.
$(() => {
	if (!document.querySelector(".cart-container")) return;
	const M = "foss_shop_delivery.cart.";
	const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
	const t = (s) => (window.__ ? __(s) : s);
	let state = {};
	let $card = null;

	// Built on the first answer of the server, which brings the texts translated: a website page does not carry the
	// app's translations.
	function build() {
		Object.assign((frappe._messages = frappe._messages || {}), state.messages || {});
		$card = $(`
			<div class="mb-3 frappe-card p-5 shop-delivery" style="display: none">
				<h6 class="mb-3">${t("Delivery")}</h6>
				<select class="form-control shop-delivery-rule"></select>
				<div class="shop-delivery-carrier mt-3"></div>
			</div>`);
		$card.on("change", ".shop-delivery-rule", function () {
			const rule = $(this).val();
			if (!rule) return;
			frappe.call({
				method: M + "set_delivery",
				args: { rule },
				freeze: true,
				callback: (r) => !r.exc && window.location.reload(),
				error: () => render(), // refused: show the cart's rule again
			});
		});
	}

	function gate() {
		const blocked = !!(state.carrier && !state.complete);
		$(".btn-place-order, .btn-request-for-quotation").prop("disabled", blocked);
	}

	function render() {
		const $host = $(".cart-payment-addresses");
		if (!$host.length) return;
		if (!$card) build();
		if (!$.contains(document, $card[0])) $host.prepend($card);
		const rules = state.rules || [];
		$card.toggle(rules.length > 0);
		const $select = $card.find(".shop-delivery-rule").empty();
		// No rule yet, or one that does not fit the current address: ask for a choice.
		const chosen = rules.some((r) => r.value === state.rule) ? state.rule : "";
		if (!chosen) $select.append(`<option value="">${esc(t("Choose delivery"))}</option>`);
		rules.forEach((r) => $select.append(`<option value="${esc(r.value)}">${esc(r.label)}</option>`));
		$select.val(chosen);
		gate();
		$(document).trigger("shop_delivery:rule", [
			{ rule: state.rule || "", carrier: state.carrier || "", $slot: $card.find(".shop-delivery-carrier") },
		]);
	}

	$(document).on("shop_delivery:complete", (e, complete) => {
		state.complete = !!complete;
		gate();
	});

	frappe.call({ method: M + "get_delivery", type: "GET" }).then((r) => {
		state = r.message || {};
		render();
	});
});
