frappe.ui.form.on("Order Follow Up", {
    setup(frm) {
        frm.set_query("sales_order", () => ({
            filters: { docstatus: 1 }
        }));
    },
    refresh(frm) {
        frm.toggle_reqd("notes", frm.doc.status === "Closed");
    },
    status(frm) {
        frm.toggle_reqd("notes", frm.doc.status === "Closed");
    }
});
