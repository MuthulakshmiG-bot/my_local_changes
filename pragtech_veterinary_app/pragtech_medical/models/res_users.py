# -*- coding: utf-8 -*-

from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'
    _description = "Res Users"
    
    is_patient = fields.Boolean('Is Patient?')
    is_doctor = fields.Boolean('Is Doctor?')


    @api.model
    def create(self, vals):
        user = super(ResUsers, self).create(vals)
        if user.is_doctor:
            self.env['medical.physician'].create({
                'res_partner_physician_id': user.partner_id.id,
                'speciality': 58,
            })

        return user


class ResPartner(models.Model):
    _inherit = 'res.partner'
    _rec_name = 'display_name'

    id_attachment = fields.Binary("ID Attachment")
    id_attachment_name = fields.Char("File Name")

    # def name_get(self):
    #     result = []
    #     for rec in self:
    #         name = rec.name or ''
    #
    #         # show phone only if context + owner = True
    #         if self.env.context.get('show_phone') and rec.is_owner:
    #             if rec.phone:
    #                 name = f"{name} - {rec.phone}"
    #             else:
    #                 name = name  # no phone → only name
    #
    #         result.append((rec.id, name))
    #     return result

    display_name = fields.Char(compute="_compute_display_name")

    def _compute_display_name(self):
        for rec in self:
            if rec.is_owner:
                if rec.phone:
                    rec.display_name = f"{rec.name} - {rec.phone}"
                else:
                    rec.display_name = rec.name
            else:
                rec.display_name = rec.name

    @api.model
    def name_search(self, name='', args=None, operator='ilike', limit=100):
        args = args or []
        domain = ['|', ('name', operator, name), ('phone', operator, name)]
        return self.search(domain + args, limit=limit).name_get()