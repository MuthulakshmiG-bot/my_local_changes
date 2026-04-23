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

    def _send_expiry_notification(self, days_before=None):
        self.ensure_one()

        _logger.info('_send_expiry_notification called — doc: "%s", days_before: %s', self.document_name, days_before)

        recipients = self.notify_employee_ids.filtered('work_email')

        _logger.info('Total notify_employee_ids: %d, with work_email: %d',
            len(self.notify_employee_ids), len(recipients))

        if not recipients:
            _logger.info('Document "%s" — no notify employees with work_email, skipping.', self.document_name)
            return

        owner = self._get_owner_display()
        days_label = str(days_before) if days_before else '?'
        expiry_str = self.expiry_date.strftime('%d %B %Y') if self.expiry_date else _('N/A')

        subject = _('\u26a0\ufe0f Document Expiry Reminder (%s days): %s', days_label, self.document_name)

        body_html = """
<div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9; border-radius: 8px;">
  <div style="background-color: #d9534f; padding: 20px 24px; border-radius: 6px 6px 0 0; text-align: center;">
    <h1 style="color: #ffffff; margin: 0; font-size: 22px;">&#x26A0;&#xFE0F; Document Expiry Reminder</h1>
  </div>
  <div style="background-color: #ffffff; padding: 28px 24px; border: 1px solid #e0e0e0; border-top: none; border-radius: 0 0 6px 6px;">
    <p style="font-size: 15px; color: #333333; margin-top: 0;">Hello,</p>
    <p style="font-size: 15px; color: #333333;">
      This is an automated reminder that the following document will expire in
      <strong>%(days_label)s day(s)</strong>.
      Please take the necessary action to renew or update it before the expiry date.
    </p>
    <table style="width: 100%%; border-collapse: collapse; margin: 20px 0; font-size: 14px;">
      <tr style="background-color: #f2f2f2;">
        <td style="padding: 10px 14px; font-weight: bold; color: #555; width: 40%%; border: 1px solid #ddd;">Document Name</td>
        <td style="padding: 10px 14px; color: #222; border: 1px solid #ddd;">%(doc_name)s</td>
      </tr>
      <tr>
        <td style="padding: 10px 14px; font-weight: bold; color: #555; border: 1px solid #ddd;">Employee / Company</td>
        <td style="padding: 10px 14px; color: #222; border: 1px solid #ddd;">%(owner)s</td>
      </tr>
      <tr style="background-color: #f2f2f2;">
        <td style="padding: 10px 14px; font-weight: bold; color: #555; border: 1px solid #ddd;">Expiry Date</td>
        <td style="padding: 10px 14px; color: #d9534f; font-weight: bold; border: 1px solid #ddd;">%(expiry)s</td>
      </tr>
      <tr>
        <td style="padding: 10px 14px; font-weight: bold; color: #555; border: 1px solid #ddd;">Days Remaining</td>
        <td style="padding: 10px 14px; border: 1px solid #ddd;">
          <span style="background-color: #d9534f; color: #fff; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 13px;">
            %(days_label)s day(s)
          </span>
        </td>
      </tr>
    </table>
    <div style="background-color: #fff3cd; border-left: 4px solid #f0ad4e; padding: 14px 18px; margin: 20px 0; border-radius: 4px;">
      <p style="margin: 0; font-size: 14px; color: #856404;">
        <strong>Action Required:</strong> Please log in to your HR system to upload the renewed document or contact the HR department if assistance is needed.
      </p>
    </div>
    <p style="font-size: 13px; color: #888; margin-top: 28px; border-top: 1px solid #eee; padding-top: 14px;">
      This is an automated notification. Please do not reply to this email.<br/>
      If you believe you received this in error, please contact your HR department.
    </p>
  </div>
</div>
""" % {
            'days_label': days_label,
            'doc_name': self.document_name,
            'owner': owner,
            'expiry': expiry_str,
        }

        for employee in recipients:
            _logger.info('Sending mail — employee: %s, email: %s', employee.name, employee.work_email)
            try:
                mail = self.env['mail.mail'].sudo().create({
                    'subject': subject,
                    'body_html': body_html,
                    'email_to': employee.work_email,
                })
                mail.sudo().send()
                _logger.info('Mail sent successfully to %s for document "%s".', employee.work_email, self.document_name)
            except Exception as e:
                _logger.error('Failed to send mail to %s for doc %s: %s', employee.work_email, self.id, e)

        partner_ids = []
        for emp in self.notify_employee_ids:
            _logger.info('Checking internal notify — employee: %s, user_id: %s', emp.name, emp.user_id)
            if emp.user_id and emp.user_id.partner_id:
                partner_ids.append(emp.user_id.partner_id.id)
                _logger.info('Partner added for internal notification: %s (id: %s)', emp.user_id.partner_id.name, emp.user_id.partner_id.id)
            else:
                _logger.info('Employee "%s" has no linked Odoo user — skipping internal notification.', emp.name)

        if partner_ids:
            internal_body = _(
                "<p><strong>Document Expiry Reminder — %(days)s day(s) remaining</strong></p>"
                "<ul>"
                "<li><b>Document:</b> %(doc)s</li>"
                "<li><b>Employee / Company:</b> %(owner)s</li>"
                "<li><b>Expiry Date:</b> %(expiry)s</li>"
                "</ul>"
                "<p>Please take action before the document expires.</p>",
                days=days_label,
                doc=self.document_name,
                owner=owner,
                expiry=expiry_str,
            )
            try:
                self.message_notify(
                    subject=subject,
                    body=internal_body,
                    partner_ids=partner_ids,
                )
                _logger.info('Internal notification sent for document "%s" to partner ids %s.', self.document_name, partner_ids)
            except Exception as e:
                _logger.error('Failed to send internal notification for doc %s: %s', self.id, e)
        else:
            _logger.info('No partners found for internal notification for document "%s".', self.document_name)

    @api.model
    def _cron_send_expiry_notifications(self):
        today = date.today()
        _logger.info('Cron started — today: %s', today)

        def send_for_range(days_before, notified_field, extra_domain=[]):
            target_date = today + timedelta(days=days_before)
            _logger.info('Checking %d-day window — target_date: %s', days_before, target_date)
            docs = self.search([
                ('expiry_date', '=', target_date),
                (notified_field, '=', False),
                ('notify_employee_ids', '!=', False),
            ] + extra_domain)
            _logger.info('Found %d document(s) for %d-day window.', len(docs), days_before)
            for doc in docs:
                _logger.info('Processing doc: "%s" (id: %s)', doc.document_name, doc.id)
                try:
                    doc._send_expiry_notification(days_before=days_before)
                    doc[notified_field] = True
                    _logger.info('Flag "%s" set to True for doc "%s".', notified_field, doc.document_name)
                except Exception as e:
                    _logger.error('Failed to send %s-day notice for doc %s: %s', days_before, doc.id, e)
            return len(docs)

        c30 = send_for_range(30, 'notified_30')
        c23 = send_for_range(23, 'notified_23')
        c16 = send_for_range(16, 'notified_16')
        c7 = send_for_range(7, 'notified_7')

        _logger.info('Cron finished — 30d: %d, 23d: %d, 16d: %d, 7d: %d', c30, c23, c16, c7)
