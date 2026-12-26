// Append once at the end of public/js/sales_order.js. No customer data is interpolated.
frappe.ui.form.on("Sales Order", {
    refresh(frm) {
        if (frm.doc.docstatus !== 1 || !frappe.model.can_read("Order Follow Up")) return;
        frm.add_custom_button(__("My Follow Up Summary"), async () => {
            const response = await fetch("/api/method/order_lab.api.my_queue", {
                method: "GET",
                credentials: "same-origin",
                headers: {Accept: "application/json"}
            }).catch(() => null);
            const data = response && response.ok
                ? await response.json().catch(() => null) : null;
            if (!Array.isArray(data?.message)) {
                frappe.msgprint(__("Could not read the queue. Check permissions and connection."));
                return;
            }
            const rows = data.message;
            const count = label => rows.filter(r => r.bucket === label).length;
            const text = [
                "My open follow-ups among the first 20 candidates",
                "Overdue " + count("Overdue"),
                "Today " + count("Today"),
                "Next two days " + count("Soon"),
                "Later " + count("Upcoming")
            ];
            frappe.msgprint({title: __("My Follow Up Summary"), message: text.join("<br>")});
        });
    }
});
