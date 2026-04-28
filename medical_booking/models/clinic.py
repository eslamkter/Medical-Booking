from odoo import models, fields, api
from datetime import date, datetime, time


class MedicalClinic(models.Model):
    _name = 'medical.clinic'
    _description = 'Medical Clinic'
    _rec_name = 'name'
    _order = 'name'

    name = fields.Char(string='Clinic Name', required=True)
    code = fields.Char(string='Clinic Code', required=True)
    color = fields.Integer(string='Color Index', default=0)
    visit_price = fields.Float(string='Booking Price', required=True, default=0.0)
    currency_id = fields.Many2one('res.currency', string='Currency',
                                   default=lambda self: self.env.company.currency_id)
    description = fields.Text(string='Description')
    active = fields.Boolean(default=True)
    doctor_ids = fields.Many2many('medical.doctor', string='Doctors')
    service_ids = fields.One2many('medical.clinic.service', 'clinic_id', string='Additional Services')

    appointment_ids = fields.One2many('medical.appointment', 'clinic_id', string='Appointments')
    appointment_count = fields.Integer(
        string='Total Appointments',
        compute='_compute_counts',
        store=True,
    )
    today_appointment_count = fields.Integer(
        string="Today's Appointments",
        compute='_compute_counts',
        store=True,
    )

    @api.depends('appointment_ids', 'appointment_ids.state', 'appointment_ids.appointment_date')
    def _compute_counts(self):
        today = date.today()
        for rec in self:
            active_apts = rec.appointment_ids.filtered(lambda a: a.state != 'cancelled')
            rec.appointment_count = len(active_apts)
            rec.today_appointment_count = len(
                active_apts.filtered(lambda a: a.appointment_date.date() == today)
            )

    def action_view_appointments(self):
        return {
            'name': 'Appointments — %s' % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'medical.appointment',
            'view_mode': 'list,kanban,form',
            'domain': [('clinic_id', '=', self.id)],
            'context': {'default_clinic_id': self.id},
        }

    def action_view_today_appointments(self):
        today = date.today()
        return {
            'name': "Today\'s Appointments — %s" % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'medical.appointment',
            'view_mode': 'list,kanban,form',
            'domain': [
                ('clinic_id', '=', self.id),
                ('appointment_date', '>=', datetime.combine(today, time.min)),
                ('appointment_date', '<=', datetime.combine(today, time.max)),
            ],
            'context': {'default_clinic_id': self.id},
        }


class MedicalClinicService(models.Model):
    _name = 'medical.clinic.service'
    _description = 'Clinic Additional Service'
    _rec_name = 'name'
    _order = 'clinic_id, name'

    clinic_id = fields.Many2one('medical.clinic', string='Clinic', required=True, ondelete='cascade')
    name = fields.Char(string='Service Name', required=True)
    code = fields.Char(string='Service Code')
    price = fields.Float(string='Price', required=True, default=0.0)
    currency_id = fields.Many2one('res.currency', string='Currency',
                                   related='clinic_id.currency_id', store=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(default=True)
