/** @odoo-module **/
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart, useState } from "@odoo/owl";

class MedicalDashboard extends Component {
    static template = "medical_booking.Dashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({
            todayBookings: 0,
            todayRevenue: 0,
            paidToday: 0,
            pendingPayment: 0,
            doneCount: 0,
            inProgressCount: 0,
            unpaidCount: 0,
            clinicStats: [],
            queueItems: [],
            todayLabel: "",
            loading: true,
        });
        onWillStart(async () => {
            await this.loadDashboardData();
        });
    }

    async loadDashboardData() {
        const today = new Date();
        const dateStr = today.toISOString().split("T")[0];

        // Today label
        this.state.todayLabel = today.toLocaleDateString("en-US", {
            weekday: "long",
            year: "numeric",
            month: "long",
            day: "numeric",
        });

        const appointments = await this.orm.searchRead(
            "medical.appointment",
            [
                ["appointment_date", ">=", dateStr + " 00:00:00"],
                ["appointment_date", "<=", dateStr + " 23:59:59"],
                ["state", "!=", "cancelled"],
            ],
            ["clinic_id", "patient_id", "total_amount", "amount_paid",
             "payment_state", "state", "queue_number"],
            { order: "queue_number asc" }
        );

        this.state.todayBookings = appointments.length;
        this.state.doneCount = appointments.filter(a => a.state === "done").length;
        this.state.inProgressCount = appointments.filter(a => a.state === "in_progress").length;
        this.state.unpaidCount = appointments.filter(a => a.payment_state === "unpaid").length;
        this.state.todayRevenue = appointments.reduce((s, a) => s + a.total_amount, 0);
        this.state.paidToday = appointments
            .filter(a => a.payment_state === "paid")
            .reduce((s, a) => s + a.amount_paid, 0);
        this.state.pendingPayment = appointments
            .filter(a => a.payment_state !== "paid")
            .reduce((s, a) => s + (a.total_amount - a.amount_paid), 0);

        // Group by clinic
        const clinicMap = {};
        for (const apt of appointments) {
            const clinicId = apt.clinic_id[0];
            const clinicName = apt.clinic_id[1];
            if (!clinicMap[clinicId]) {
                clinicMap[clinicId] = { id: clinicId, name: clinicName, count: 0, revenue: 0, done: 0, unpaid: 0 };
            }
            clinicMap[clinicId].count++;
            clinicMap[clinicId].revenue += apt.total_amount;
            if (apt.state === "done") clinicMap[clinicId].done++;
            if (apt.payment_state === "unpaid") clinicMap[clinicId].unpaid++;
        }
        this.state.clinicStats = Object.values(clinicMap).sort((a, b) => b.count - a.count);

        // Live queue: only booked + in_progress
        this.state.queueItems = appointments.filter(
            a => a.state === "draft" || a.state === "in_progress" || a.state === "done"
        );

        this.state.loading = false;
    }

    async refresh() {
        this.state.loading = true;
        await this.loadDashboardData();
    }

    openTodayAppointments() {
        this.action.doAction("medical_booking.action_medical_appointment_today");
    }

    openNewAppointment() {
        this.action.doAction("medical_booking.action_medical_appointment_new");
    }

    openClinicAppointments(clinicId) {
        const today = new Date().toISOString().split("T")[0];
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Today's Appointments",
            res_model: "medical.appointment",
            view_mode: "list,form",
            domain: [
                ["clinic_id", "=", clinicId],
                ["appointment_date", ">=", today + " 00:00:00"],
                ["appointment_date", "<=", today + " 23:59:59"],
            ],
        });
    }

    formatAmount(value) {
        if (!value && value !== 0) return "—";
        return new Intl.NumberFormat("en-US", {
            minimumFractionDigits: 2,
            maximumFractionDigits: 2,
        }).format(value);
    }
}

registry.category("actions").add("medical_booking.dashboard", MedicalDashboard);
