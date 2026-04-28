from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime


class MedicalAppointment(models.Model):
    _name = 'medical.appointment'
    _description = 'Medical Appointment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'booking_ref'
    _order = 'appointment_date desc, queue_number asc'

    booking_ref = fields.Char(string='Booking Reference', readonly=True, default='New', copy=False)
    queue_number = fields.Integer(string='Queue #', readonly=True, copy=False)
    appointment_date = fields.Datetime(string='Booking Date & Time', required=True,
                                        default=fields.Datetime.now, tracking=True)
    patient_id = fields.Many2one('medical.patient', string='Patient', required=True,
                                  tracking=True, ondelete='restrict')
    clinic_id = fields.Many2one('medical.clinic', string='Clinic', required=True,
                                 tracking=True, ondelete='restrict')
    doctor_id = fields.Many2one('medical.doctor', string='Doctor', tracking=True,
                                 domain="[('clinic_ids', 'in', [clinic_id])]")
    complaint = fields.Text(string='Patient Complaint / Reason for Visit')

    state = fields.Selection([
        ('draft', 'Booked'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', tracking=True)

    # Payment
    visit_price = fields.Float(string='Visit Fee', related='clinic_id.visit_price', store=True)
    currency_id = fields.Many2one('res.currency', related='clinic_id.currency_id', store=True)
    additional_service_ids = fields.One2many('medical.appointment.service', 'appointment_id',
                                              string='Additional Services')
    additional_total = fields.Float(string='Additional Services Total', compute='_compute_totals', store=True)
    total_amount = fields.Float(string='Total Amount', compute='_compute_totals', store=True)

    # payment_state is stored so it persists across programmatic updates
    payment_state = fields.Selection([
        ('unpaid', 'Unpaid'),
        ('partial', 'Partial'),
        ('paid', 'Paid'),
    ], string='Payment Status', default='unpaid', tracking=True, store=True,
       compute='_compute_payment_state')

    amount_paid = fields.Float(string='Amount Paid', default=0.0, tracking=True)
    amount_due = fields.Float(string='Amount Due', compute='_compute_totals', store=True)
    notes = fields.Text(string='Notes')
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)

    @api.depends('visit_price', 'additional_service_ids.subtotal', 'amount_paid')
    def _compute_totals(self):
        for rec in self:
            rec.additional_total = sum(rec.additional_service_ids.mapped('subtotal'))
            rec.total_amount = rec.visit_price + rec.additional_total
            rec.amount_due = rec.total_amount - rec.amount_paid

    @api.depends('amount_paid', 'total_amount')
    def _compute_payment_state(self):
        for rec in self:
            if rec.total_amount > 0 and rec.amount_paid >= rec.total_amount:
                rec.payment_state = 'paid'
            elif rec.amount_paid > 0:
                rec.payment_state = 'partial'
            else:
                rec.payment_state = 'unpaid'

    @api.onchange('clinic_id')
    def _onchange_clinic_id(self):
        self.doctor_id = False
        if self.clinic_id:
            self.visit_price = self.clinic_id.visit_price

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('booking_ref', 'New') == 'New':
                vals['booking_ref'] = self.env['ir.sequence'].next_by_code('medical.appointment') or 'New'
            # Assign queue number for today per clinic
            if 'clinic_id' in vals and 'appointment_date' in vals:
                apt_date = vals['appointment_date']
                if isinstance(apt_date, str):
                    apt_date = datetime.strptime(apt_date[:19], '%Y-%m-%d %H:%M:%S')
                date_start = apt_date.replace(hour=0, minute=0, second=0, microsecond=0)
                date_end = apt_date.replace(hour=23, minute=59, second=59, microsecond=999999)
                existing = self.search([
                    ('clinic_id', '=', vals['clinic_id']),
                    ('appointment_date', '>=', date_start),
                    ('appointment_date', '<=', date_end),
                    ('state', '!=', 'cancelled'),
                ])
                vals['queue_number'] = len(existing) + 1
        return super().create(vals_list)

    def action_start(self):
        self.state = 'in_progress'

    def action_done(self):
        if self.payment_state != 'paid':
            raise ValidationError(_('Please mark the appointment as fully paid before completing it.'))
        self.state = 'done'

    def action_cancel(self):
        self.state = 'cancelled'

    def action_reset(self):
        self.state = 'draft'

    def action_print_receipt(self):
        return self.env.ref('medical_booking.action_appointment_receipt_report').report_action(self)

    def action_mark_paid(self):
        for rec in self:
            rec.amount_paid = rec.total_amount
            # payment_state will auto-compute, but force a write to trigger recompute
