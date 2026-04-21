from odoo import models, fields


class ResCompany(models.Model):
    _inherit = 'res.company'

    document_ids = fields.One2many(
        comodel_name='l4e.employee.document',
        inverse_name='company_id',
        string='Company Documents',
        copy=True,
    )

    document_count = fields.Integer(
        string='Document Count',
        compute='_compute_document_count',
    )

    expiring_document_count = fields.Integer(
        string='Expiring Documents',
        compute='_compute_document_count',
        help='Number of documents expiring within 30 days.',
    )

    def _compute_document_count(self):
        for company in self:
            docs = company.document_ids
            company.document_count = len(docs)
            company.expiring_document_count = len(
                docs.filtered(lambda d: d.expiry_status == 'soon')
            )
