from odoo import models, fields, api

class MedicalAppointmentService(models.Model):
    _name = 'medical.appointment.service'
    _description = 'Appointment Additional Service'

    appointment_id = fields.Many2one('medical.appointment', string='Appointment',
                                      required=True, ondelete='cascade')
    service_id = fields.Many2one('medical.clinic.service', string='Service',
                                  required=True,
                                  domain="[('clinic_id', '=', parent.clinic_id)]")
    name = fields.Char(string='Service Name', related='service_id.name', store=True)
    qty = fields.Float(string='Quantity', default=1.0)
    price = fields.Float(string='Unit Price')
    subtotal = fields.Float(string='Subtotal', compute='_compute_subtotal', store=True)
    notes = fields.Char(string='Notes')

    @api.onchange('service_id')
    def _onchange_service_id(self):
        if self.service_id:
            self.price = self.service_id.price

    @api.depends('qty', 'price')
    def _compute_subtotal(self):
        for rec in self:
            rec.subtotal = rec.qty * rec.price
