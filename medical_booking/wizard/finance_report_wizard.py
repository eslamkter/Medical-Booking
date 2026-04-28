from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import datetime, time


class MedicalFinanceReportWizard(models.TransientModel):
    _name = 'medical.finance.report.wizard'
    _description = 'Finance Report Wizard'

    date_from = fields.Date(string='From Date', required=True,
                             default=lambda self: fields.Date.context_today(self).replace(day=1))
    date_to = fields.Date(string='To Date', required=True,
                           default=fields.Date.context_today)
    clinic_ids = fields.Many2many('medical.clinic', string='Clinics',
                                   help='Leave empty to include all clinics')
    state = fields.Selection([
        ('all', 'All (except cancelled)'),
        ('done', 'Completed only'),
        ('paid', 'Fully Paid only'),
    ], string='Filter by Status', default='all')

    @api.constrains('date_from', 'date_to')
    def _check_dates(self):
        for rec in self:
            if rec.date_from > rec.date_to:
                raise ValidationError(_('From Date must be before To Date.'))

    def action_generate_report(self):
        # Convert date to datetime for Datetime field comparison (timezone-safe)
        date_from_dt = datetime.combine(self.date_from, time.min)
        date_to_dt = datetime.combine(self.date_to, time.max)

        domain = [
            ('appointment_date', '>=', fields.Datetime.to_string(date_from_dt)),
            ('appointment_date', '<=', fields.Datetime.to_string(date_to_dt)),
            ('state', '!=', 'cancelled'),
        ]
        if self.clinic_ids:
            domain.append(('clinic_id', 'in', self.clinic_ids.ids))
        if self.state == 'done':
            domain.append(('state', '=', 'done'))
        elif self.state == 'paid':
            domain.append(('payment_state', '=', 'paid'))

        appointments = self.env['medical.appointment'].search(domain)
        return {
            'name': _('Finance Report: %s to %s') % (self.date_from, self.date_to),
            'type': 'ir.actions.act_window',
            'res_model': 'medical.appointment',
            'view_mode': 'pivot,graph,list',
            'domain': [('id', 'in', appointments.ids)],
            'context': {'search_default_group_clinic': 1},
        }
