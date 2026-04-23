from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    qid_number = fields.Char(string='QID No')

    employment_number = fields.Char(
        string='Employment Number',
        copy=False,
        readonly=True,
    )

    end_of_probation_date = fields.Date(
        string='End of Probation Date',
    )

    basic_salary = fields.Monetary(
        string='Basic Salary',
        currency_field='currency_id',
        default=0.0,
    )
    food_allowance = fields.Monetary(
        string='Food Allowance',
        currency_field='currency_id',
        default=0.0,
    )
    transport_allowance = fields.Monetary(
        string='Transport Allowance',
        currency_field='currency_id',
        default=0.0,
    )
    accommodation_allowance = fields.Monetary(
        string='Accommodation Allowance',
        currency_field='currency_id',
        default=0.0,
    )
    other_allowance = fields.Monetary(
        string='Other Allowance',
        currency_field='currency_id',
        default=0.0,
    )
    total_allowances = fields.Monetary(
        string='Total Allowances',
        currency_field='currency_id',
        compute='_compute_total_allowances',
        store=True,
    )

    @api.depends(
        'basic_salary', 'food_allowance',
        'transport_allowance', 'accommodation_allowance',
        'other_allowance',
    )
    def _compute_total_allowances(self):
        for emp in self:
            emp.total_allowances = (
                emp.basic_salary
                + emp.food_allowance
                + emp.transport_allowance
                + emp.accommodation_allowance
                + emp.other_allowance
            )

    @api.constrains(
        'wage',
        'basic_salary', 'food_allowance',
        'transport_allowance', 'accommodation_allowance',
        'other_allowance',
    )
    def _check_allowances_not_exceed_wage(self):
        for emp in self:
            wage = emp.wage or 0.0
            total = (
                emp.basic_salary
                + emp.food_allowance
                + emp.transport_allowance
                + emp.accommodation_allowance
                + emp.other_allowance
            )
            if wage and total > wage:
                raise ValidationError(_(
                    'The total of all allowances (%(total).2f) cannot exceed '
                    "the employee's wage (%(wage).2f).\n\n"
                    'Please reduce one or more allowance values.',
                    total=total,
                    wage=wage,
                ))

    @api.onchange('hiring_date')
    def _onchange_hiring_date(self):
        if self.hiring_date:
            self.end_of_probation_date = self.hiring_date + relativedelta(months=6)
        else:
            self.end_of_probation_date = False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('employment_number'):
                vals['employment_number'] = self._generate_employment_number()
        return super().create(vals_list)

    def _generate_employment_number(self):
        last_employee = self.search(
            [('employment_number', '!=', False)],
            order='employment_number desc',
            limit=1,
        )
        if last_employee and last_employee.employment_number:
            try:
                last_number = int(last_employee.employment_number)
                return str(last_number + 1).zfill(3)
            except ValueError:
                pass
        return '001'

    document_ids = fields.One2many(
        comodel_name='l4e.employee.document',
        inverse_name='employee_id',
        string='Documents',
        copy=True,
    )

    document_count = fields.Integer(
        string='Document Count',
        compute='_compute_document_count',
    )

    expiring_document_count = fields.Integer(
        string='Expiring Documents',
        compute='_compute_document_count',
    )

    def _compute_document_count(self):
        for emp in self:
            docs = emp.document_ids
            emp.document_count = len(docs)
            emp.expiring_document_count = len(
                docs.filtered(lambda d: d.expiry_status == 'soon')
            )
