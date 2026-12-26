frappe.ui.form.on("Sales Order", {
    refresh(frm) {
        const so = frm.doc;
        if (so.docstatus !== 1 || !frappe.model.can_create("Order Follow Up")) return;
        if (["Closed", "On Hold", "Cancelled", "Completed"].includes(so.status)) return;
        if (Number(so.per_delivered || 0) >= 100) return;
        frm.add_custom_button(__("New Follow Up"), () => {
            frappe.new_doc("Order Follow Up", {sales_order: so.name});
        });
    }
});
