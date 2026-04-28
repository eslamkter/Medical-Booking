from odoo import models, fields, api

class MedicalPatient(models.Model):
    _name = 'medical.patient'
    _description = 'Medical Patient'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'name'

    name = fields.Char(string='Full Name', required=True, tracking=True)
    ref = fields.Char(string='Patient ID', readonly=True, default='New')
    phone = fields.Char(string='Phone', required=True, tracking=True)
    phone2 = fields.Char(string='Alternate Phone')
    email = fields.Char(string='Email')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
    ], string='Gender', required=True)
    dob = fields.Date(string='Date of Birth')
    age = fields.Integer(string='Age', compute='_compute_age', store=True)
    blood_type = fields.Selection([
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    ], string='Blood Type')
    address = fields.Text(string='Address')
    notes = fields.Text(string='Medical Notes')
    active = fields.Boolean(default=True)

    appointment_ids = fields.One2many('medical.appointment', 'patient_id', string='Appointments')
    appointment_count = fields.Integer(string='Total Visits', compute='_compute_appointment_count', store=True)
    last_visit = fields.Datetime(string='Last Visit', compute='_compute_last_visit', store=True)

    @api.depends('dob')
    def _compute_age(self):
        from datetime import date
        for rec in self:
            if rec.dob:
                today = date.today()
                rec.age = today.year - rec.dob.year - (
                    (today.month, today.day) < (rec.dob.month, rec.dob.day)
                )
            else:
                rec.age = 0

    @api.depends('appointment_ids', 'appointment_ids.state')
    def _compute_appointment_count(self):
        for rec in self:
            rec.appointment_count = len(rec.appointment_ids.filtered(lambda a: a.state != 'cancelled'))

    @api.depends('appointment_ids.appointment_date')
    def _compute_last_visit(self):
        for rec in self:
            visits = rec.appointment_ids.filtered(lambda a: a.state == 'done')
            rec.last_visit = max(visits.mapped('appointment_date')) if visits else False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('ref', 'New') == 'New':
                vals['ref'] = self.env['ir.sequence'].next_by_code('medical.patient') or 'New'
        return super().create(vals_list)

    def action_view_appointments(self):
        return {
            'name': 'Appointments - %s' % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'medical.appointment',
            'view_mode': 'list,form',
            'domain': [('patient_id', '=', self.id)],
            'context': {'default_patient_id': self.id},
        }
