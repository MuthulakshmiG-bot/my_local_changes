from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import date, timedelta
import logging

_logger = logging.getLogger(__name__)


class EmployeeDocument(models.Model):
    _name = 'l4e.employee.document'
    _description = 'Employee Document'
    _order = 'expiry_date asc, document_name asc'

    document_name = fields.Char(string='Document Name', required=True)
    document_file = fields.Binary(string='Document', attachment=True)
    document_filename = fields.Char(string='File Name')
    expiry_date = fields.Date(string='Expiry Date')

    notified_30 = fields.Boolean(string='30-Day Notification Sent', default=False, copy=False)
    notified_23 = fields.Boolean(string='23-Day Notification Sent', default=False, copy=False)
    notified_16 = fields.Boolean(string='16-Day Notification Sent', default=False, copy=False)
    notified_7 = fields.Boolean(string='7-Day Notification Sent', default=False, copy=False)

    notify_employee_ids = fields.Many2many(
        comodel_name='hr.employee',
        relation='l4e_document_notify_employee_rel',
        column1='document_id',
        column2='employee_id',
        string='Notify Employees',
    )

    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', ondelete='cascade', index=True)
    company_id = fields.Many2one(comodel_name='res.company', string='Company', ondelete='cascade', index=True)

    days_to_expiry = fields.Integer(string='Days to Expiry', compute='_compute_days_to_expiry', store=False)
    expiry_status = fields.Selection(
        selection=[('ok', 'Valid'), ('soon', 'Expiring Soon'), ('expired', 'Expired'), ('no_date', 'No Expiry Date')],
        string='Status',
        compute='_compute_days_to_expiry',
        store=False,
    )

    @api.constrains('employee_id', 'company_id')
    def _check_single_parent(self):
        for rec in self:
            if rec.employee_id and rec.company_id:
                raise ValidationError(_('A document cannot belong to both an Employee and a Company simultaneously.'))

    @api.depends('expiry_date')
    def _compute_days_to_expiry(self):
        today = date.today()
        for rec in self:
            if not rec.expiry_date:
                rec.days_to_expiry = 0
                rec.expiry_status = 'no_date'
            else:
                delta = (rec.expiry_date - today).days
                rec.days_to_expiry = delta
                if delta < 0:
                    rec.expiry_status = 'expired'
                elif delta <= 30:
                    rec.expiry_status = 'soon'
                else:
                    rec.expiry_status = 'ok'

    def _get_owner_display(self):
        self.ensure_one()
        if self.employee_id:
            return self.employee_id.name
        if self.company_id:
            return self.company_id.name
        return _('Unknown')

    def _send_expiry_notification(self, template_xmlid):
        self.ensure_one()
        template = self.env.ref(template_xmlid, raise_if_not_found=False)
        if not template:
            _logger.warning('Mail template %s not found.', template_xmlid)
            return

        recipients = self.notify_employee_ids.filtered('work_email')
        if not recipients:
            _logger.info('Document "%s" has no notify employees with work email — skipping.', self.document_name)
            return

        for employee in recipients:
            try:
                template.send_mail(
                    self.id,
                    email_values={'email_to': employee.work_email},
                    force_send=True,
                )
                _logger.info('Mail sent to %s for document "%s".', employee.work_email, self.document_name)
            except Exception as e:
                _logger.error('Failed to send mail to %s for doc %s: %s', employee.work_email, self.id, e)

    @api.model
    def _cron_send_expiry_notifications(self):
        today = date.today()

        def send_for_range(days_before, notified_field, extra_domain=[]):
            target_date = today + timedelta(days=days_before)
            docs = self.search([
                ('expiry_date', '=', target_date),
                (notified_field, '=', False),
                ('notify_employee_ids', '!=', False),
            ] + extra_domain)
            for doc in docs:
                try:
                    doc._send_expiry_notification('l4e_employee_documents.mail_template_document_expiry')
                    doc[notified_field] = True
                except Exception as e:
                    _logger.error('Failed to send %s-day notice for doc %s: %s', days_before, doc.id, e)
            return len(docs)

        c30 = send_for_range(30, 'notified_30')
        c23 = send_for_range(23, 'notified_23')
        c16 = send_for_range(16, 'notified_16')
        c7 = send_for_range(7, 'notified_7')

        _logger.info('Document expiry cron done — 30d: %d, 23d: %d, 16d: %d, 7d: %d', c30, c23, c16, c7)