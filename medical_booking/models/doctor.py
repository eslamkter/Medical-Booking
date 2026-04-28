from odoo import models, fields

class MedicalDoctor(models.Model):
    _name = 'medical.doctor'
    _description = 'Medical Doctor'
    _inherit = ['mail.thread']
    _rec_name = 'name'
    _order = 'name'

    name = fields.Char(string='Doctor Name', required=True, tracking=True)
    specialization = fields.Char(string='Specialization')
    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')
    clinic_ids = fields.Many2many('medical.clinic', string='Clinics')
    active = fields.Boolean(default=True)
    appointment_count = fields.Integer(string='Total Appointments', compute='_compute_appointment_count')

    def _compute_appointment_count(self):
        for rec in self:
            rec.appointment_count = self.env['medical.appointment'].search_count([
                ('doctor_id', '=', rec.id), ('state', '!=', 'cancelled')
            ])

    def action_view_appointments(self):
        return {
            'name': 'Appointments - Dr. %s' % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'medical.appointment',
            'view_mode': 'list,form',
            'domain': [('doctor_id', '=', self.id)],
        }
