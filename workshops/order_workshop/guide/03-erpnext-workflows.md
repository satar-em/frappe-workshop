# 03 — ERPNext workflows

This document covers chapters 7–8: create a small buying/selling scenario, inspect the Sales Order DocType and understand why server-side permission checks matter.

## Chapter 07 — Purchasing, sales and stock

Use the development site to follow a purchase through receipt, then a sale through delivery and payment. Choose English in the Setup Wizard so that form names match the documentation. Select the country, base currency, fiscal year, time zone and chart of accounts that make sense for your fictional scenario.

Changing the base currency after transactions have been posted is difficult. This exercise does not validate tax compliance for any specific country. Assume zero discounts and zero taxes.

### Create the sample master data

Use Desk search to find each form by its English name and click **New**. Select values that belong to the same company. Use one company, one currency and one warehouse.

| Form | Sample value | What to check |
| --- | --- | --- |
| Company | `Lab Trading` with abbreviation `LAB` | Fiscal year includes the current date. |
| Warehouse | `Main` (no child warehouse) | Company is `LAB`; **Is Group** is disabled. |
| Supplier | `Lab Supply` | Select a valid supplier group. |
| Customer | `Lab Retail` | Select a valid customer group and territory. |
| Item | `LAB-01`, stock UOM `Nos` | Enable **Maintain Stock** and allow buying and selling. |
| Price | Purchase 100; sale 150 | Set the unit rate in the appropriate price list and currency. |

### Record the purchase and sale

Create and submit a Purchase Order for 10 units at a purchase rate of 100. From the submitted order, create a Purchase Receipt and submit it. Then create a Purchase Invoice from the receipt. Do not enable an option that updates stock a second time.

Create and submit a Sales Order for 3 units at a selling rate of 150. Before delivery, compare actual stock with reserved or projected quantities. Create a Delivery Note from the order and submit it. Then create and submit a Sales Invoice from the delivery.

### Reconcile stock and accounts

Use a Payment Entry to settle the sales invoice in full. Check that the Stock Ledger shows 7 units remaining and Accounts Receivable shows zero outstanding for that invoice.

With no tax or discount, the sales amount is 450. If stock changes twice, inspect the links between the receipt/delivery and invoice, and check whether **Update Stock** was enabled. Do not create a second invoice to compensate for an incorrect stock update.

Submit another Sales Order and leave it undelivered. Keep one more order in Draft. These two records are useful for testing the follow-up button. Create two users with restricted roles and record each user's report output before testing any AI integration.

### Expected state after each transaction

| Submitted document | Expected stock | Expected observation |
| --- | ---: | --- |
| Purchase Order | 0 | Purchase commitment is recorded. |
| Purchase Receipt | 10 | Receipt is recorded with a base value of 1,000. |
| Purchase Invoice | 10 | Supplier liability is recorded without a duplicate stock movement. |
| Sales Order | 10 | Three units are ordered. |
| Delivery Note | 7 | Three units leave stock. |
| Sales Invoice | 7 | A receivable of 450 is recorded. |
| Payment Entry | 7 | The customer's invoice balance becomes zero. |

If the rate is zero in a transaction row, first check the price list and currency. For a Payment Entry of type **Receive**, verify the customer, bank/cash account and reference invoice. If money was received but the invoice remains open, inspect the allocation to the reference row. Creating another invoice is not the correct fix.

**Chapter complete when:** you can explain the effect of Save, Submit, delivery and payment using the stock and accounting reports.

## Chapter 08 — Code and permissions

Start with the Sales Order DocType. Its field definitions live in JSON, server behavior lives in its Python controller and form behavior lives in JavaScript. Read ERPNext's original files; do not modify them. The workshop's changes belong in the separate app created in chapter 9.

### Inspect the DocType in Bench

<!-- example: code21 -->
**Example code21 — bash.**

```bash
ls apps/erpnext/erpnext/selling/doctype/sales_order
grep -nE 'def (validate|on_submit|on_cancel)' apps/erpnext/erpnext/selling/doctype/sales_order/sales_order.py
bench --site development.localhost console
```

Open the interactive Bench console and compare the metadata with the form. Exit with Ctrl+D.

<!-- example: code22 -->
**Example code22 — python.**

```python
import frappe
meta = frappe.get_meta("Sales Order")
print([(f.fieldname, f.fieldtype) for f in meta.fields if f.fieldname in
       ("customer", "delivery_date", "items", "per_delivered")])
print(frappe.get_list("Sales Order", fields=["name", "docstatus", "status"],
                      limit=5))
```

For submittable documents, `docstatus` is `0` for Draft, `1` for Submitted and `2` for Cancelled. The business `status` is a separate field: a submitted order may still be undelivered. The administrator console is useful for learning the model, but test permissions from restricted accounts.

### Compare two accounts

As Administrator, create two test System Users in **User** and disable welcome emails. Give the first user an appropriate sales role with Read access to Sales Order. Give the second user no sales access. Inspect inherited roles in Role Permission Manager.

For a more precise test, create two customers and restrict the first user to one Customer with User Permissions. Use two separate browser profiles. Verify that direct navigation to an unauthorized Sales Order URL is also rejected; hiding a button is not an authorization boundary.

### Optional manufacturing exercise

In the fictional company, create a separate finished Item. Create a BOM that consumes two units of `LAB-01` to produce one unit of the finished Item. Check the cost and source warehouse.

Create a Work Order for one finished unit and use a Stock Entry to distinguish the material warehouse from the finished-goods warehouse. If you choose a transfer-to-WIP flow, compare the total quantity across all warehouses. With no scrap, the expected result is five units of material and one finished unit.

### Read the source

Open `sales_order.py` in the Bench VS Code window. Find `validate`, select a function call and press F12 to go to its definition. Use Shift+F12 to find references. If the language server is using the wrong interpreter, select this Bench's `env/bin/python` first.

Before writing any code, answer these questions:

1. Why is Submit different from delivery?
2. Why can an administrator's report differ from a salesperson's report?
3. If a user creates a record through the API, which checks performed only in the form would be bypassed?

The next chapters answer these questions. Frappe's ORM `get_list` applies user permissions; do not replace it with `get_all` in a user-facing endpoint without a deliberate permission design. Version 16 also refactored `get_list` and `get_all` onto the Query Builder, so custom query behavior should be covered by tests when upgrading.

**Chapter complete when:** you know where a field is defined and have two accounts with different Sales Order permissions.
