from odoo import models, fields

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    visa_attachment_ids = fields.Many2many(
        'ir.attachment',
        string='Visa Documents'
    )
    id_card_attachment_ids = fields.Many2many(
        'ir.attachment',
        'employee_id_card_attachment_rel',   # unique table
        'employee_id',
        'attachment_id',
        string='ID Card Copy'
    )
    driving_license_attachment_ids = fields.Many2many(
        'ir.attachment',
        'employee_visa_attachment_rel',      # different table
        'employee_id',
        'attachment_id',
        string = 'Driving Licence'
    )