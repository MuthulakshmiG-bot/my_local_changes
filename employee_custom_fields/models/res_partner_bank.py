from odoo import models, fields

class ResPartnerBank(models.Model):
    _inherit = 'res.partner.bank'

    iban_number = fields.Char(string="IBAN Number")
