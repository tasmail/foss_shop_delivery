# AGENTS.md

Rules for AI coding agents and humans working in this repository. The plan of the app is section 2.11 of
`docs/nova-poshta/plan.md` in `tasmail/erpnext-infra`; the rules of that repository's `AGENTS.md` apply here too.

## Scope

The app adds the buyer's choice of delivery to the Webshop cart, on top of the standard Shipping Rule and Quotation.
It has no DocType. Do not add a feature, a setting or an endpoint beyond the plan without the owner's word.

## How work is done

1. Implementation on a branch, one step per pull request.
2. The pull request is reviewed on its exact head by an independent reviewer; a later commit needs a new review.
3. **Merge** only on the owner's command, only the reviewed head, after checking the PR state and CI.
4. **Deploy** only on the owner's explicit command, QA before production.

Nothing is pushed to `main`; check a PR with `gh pr view <n> --json state,headRefName` before touching it.

## Rules

- **English everywhere** in the repository. No AI attribution, no `Co-Authored-By`, no session links, no model names.
- **No public write route.** A guest never writes; a signed-in website user writes only their own cart, never a document
  named by the browser.
- Customer texts carry no technical detail. **Do not claim what is not true** in the README or any text.

## Code conventions

- Frappe v15 and ERPNext v15 only, flit, Python `>=3.10`; `dependencies = []` in `pyproject.toml`; Webshop is optional and
  imported only inside functions, behind the installed check.
- **Tabs**, line length 110 (`ruff format`). Commit messages: one imperative English sentence.
- Logic that needs no Frappe lives in `foss_shop_delivery/delivery.py` and is unit-tested; the Frappe files stay thin, are
  omitted from the coverage gate and run in the integration job of CI.
