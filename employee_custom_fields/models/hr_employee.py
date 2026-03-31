from odoo import models, fields, api

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    # Work Tab Fields
    employment_number = fields.Char(string="Employment Number")
    first_name_english = fields.Char(string="First Name (English)")
    second_name_english = fields.Char(string="Second Name (English)")
    third_name_english = fields.Char(string="Third Name (English)")
    last_name_english = fields.Char(string="Last Name (English)")
    hiring_date = fields.Date(string="Hiring Date")

    # Personal Tab - Visa
    qid_number = fields.Char(string="QID Number", copy=False)
    qid_expiry = fields.Date(string="QID Expiry Date")

    # Passport
    passport_expiry = fields.Date(string="Passport Expiry Date")

    # Driving License
    driving_license_expiry = fields.Date(string="Driving License Expiry Date")

    # Vacation
    vacation_due_on = fields.Date(string="Vacation Due On")

    # Private Contact
    payment_method = fields.Selection([
        ('bank', 'Bank Transfer'),
        ('cash', 'Cash'),
        ('cheque', 'Cheque')
    ], string="Payment Method")

    # Assets
    assets = fields.Text(string="Assets")

    # Auto generate QID
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:   # ✅ loop through list
            if not vals.get('qid_number'):
                vals['qid_number'] = 'DEFAULT'  # or your logic

        return super().create(vals_list)
