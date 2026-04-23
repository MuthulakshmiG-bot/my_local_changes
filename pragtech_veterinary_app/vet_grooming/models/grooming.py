from odoo import models, fields


# Extend Partner (Groomer checkbox)
class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_groomer = fields.Boolean(string="Is Groomer")


# Grooming Line Model
class MedicalGroomingLine(models.Model):
    _name = 'medical.grooming.line'
    _description = 'Grooming Line'

    appointment_id = fields.Many2one('medical.appointment', ondelete='cascade')

    service_id = fields.Many2one(
        'product.product',
        string="Grooming Service",
        domain=[('type', '=', 'service')]
    )

    groomer_id = fields.Many2one(
        'res.partner',
        string="Groomer",
        domain=[('is_groomer', '=', True)]
    )

    date = fields.Datetime(default=fields.Datetime.now)

    notes = fields.Text(string="Notes")

    # Auto fetch price from product
    price = fields.Float(
        string="Price",
        related='service_id.lst_price',
        store=True,
        readonly=True
    )


class MedicalAppointment(models.Model):
    _inherit = 'medical.appointment'

    grooming_line_ids = fields.One2many(
        'medical.grooming.line',
        'appointment_id',
        string="Grooming"
    )