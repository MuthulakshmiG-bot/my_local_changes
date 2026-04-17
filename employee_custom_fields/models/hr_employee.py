from odoo import models, fields, api
from odoo.exceptions import ValidationError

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

    # Personal -> Citizenship
    resident_id = fields.Char(string = 'Resident ID')
    # Personal -> personal
    religion = fields.Selection([
        ('buddhist','Buddhist'),
        ('christian','Christian'),
        ('hindu','Hindhu'),
        ('muslim','Muslim'),
        ('other','Other'),
    ], string = "Religion")
    # Work -> work
    end_of_probation_date = fields.Date(string = 'End of Probation Date')
    main_project = fields.Text(string="Main Project")
    professional_data_start_date = fields.Date(string="Professional Data Start Date")
    professional_data_expiry_date = fields.Date(string="Professional Data Expiry Date")
    section = fields.Selection([
        ('administration','Administration'),
        ('finance','Finance'),
        ('management','Management'),
        ('operation','Operation'),
        ('sales','Sales'),
    ], string="Section")
    hierarchy_group = fields.Selection([
        ('ram','RAM'),
        ('scrubs','SCRUBS'),
    ], string="Hierarchy Group")
    work_type = fields.Selection([
        ('freelance','Freelance'),
        ('full time','Full Time'),
        ('internship','Internship'),
        ('part time','Part Time'),
    ], string="Work Type")
    supervisor = fields.Char(string = "Supervisor")
    employee_status = fields.Selection([
        ('active','Active'),
        ('terminated','Terminated'),
        ('suspended','Suspended'),
    ],string = "Employee Status")

    _sql_constraints = [
    ('qid_number_unique', 'unique(qid_number)', 'QID must be unique!')
]

    # Auto generate QID 
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:

            # If user manually enters QID → keep it but validate uniqueness
            if vals.get('qid_number'):
                existing = self.search([('qid_number', '=', vals['qid_number'])])
                if existing:
                    raise ValidationError("QID already exists!")
            else:
                # Get all existing QIDs and convert to integers
                existing_qids = self.search([]).mapped('qid_number')
                existing_qids = [int(q) for q in existing_qids if q and q.isdigit()]

                # Find smallest missing number
                next_qid = 1
                while next_qid in existing_qids:
                    next_qid += 1

                vals['qid_number'] = str(next_qid)

        return super().create(vals_list)

    
    @api.constrains('professional_data_start_date','professional_data_expiry_date')
    def _check_dates(self):
        for rec in self:
            if rec.professional_data_expiry_date and rec.professional_data_start_date:
                if rec.professional_data_expiry_date < rec.professional_data_start_date:
                    raise ValidationError('Expiry date must be greater than start date')
