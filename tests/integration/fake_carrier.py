"""A carrier app for the tests: its block is needed for the pickup rule and complete when `COMPLETE` says so."""

from tests.integration import world

COMPLETE = {"value": False}
ENTRY = {
	"carrier": "SD Test Carrier",
	"applies": "tests.integration.fake_carrier.applies",
	"is_complete": "tests.integration.fake_carrier.is_complete",
	"script": "/assets/sd_test_carrier/js/cart.js",
}


def applies(rule):
	return rule == world.PICKUP


def is_complete(quotation):
	return COMPLETE["value"]
