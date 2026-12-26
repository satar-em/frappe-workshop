const assert = require("node:assert/strict");
const forms = {};
let created = null;
global.__ = x => x;
global.frappe = {
    ui: {form: {on: (name, handlers) => forms[name] = handlers}},
    model: {can_create: () => true},
    new_doc: (name, values) => created = [name, values]
};
require("../order_lab/public/js/sales_order.js");
require("../order_lab/order_lab/doctype/order_follow_up/order_follow_up.js");
const buttons = [];
const frm = {
    doc: {docstatus: 1, name:"SO-1", per_delivered: 40, status:"To Deliver"},
    add_custom_button: (name, cb) => buttons.push(cb)
};
const refresh = forms["Sales Order"].refresh;
refresh(frm);
assert.equal(buttons.length, 1);
buttons[0]();
assert.deepEqual(created, ["Order Follow Up", {sales_order:"SO-1"}]);
for (const patch of [{docstatus:0},{per_delivered:100},{status:"On Hold"},{docstatus:2}])
    refresh({...frm, doc:{...frm.doc,...patch}});
frappe.model.can_create=()=>false;
refresh(frm);
assert.equal(buttons.length,1);
for (const status of ["Closed","Open"]) {
    forms["Order Follow Up"].status({doc:{status},toggle_reqd:(k,v)=>{
        assert.equal(k,"notes");
        assert.equal(v,status==="Closed");
    }});
}
console.log("Form and button checks passed (mock UI).");
