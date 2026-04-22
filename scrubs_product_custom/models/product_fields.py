from odoo import models, fields, api


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    # New Field
    expiry_date = fields.Date(string="Expiry Date", required=True)
    product_code = fields.Char(string="Product Code", required=True)
    # Make existing fields required
    barcode = fields.Char(required=True)
