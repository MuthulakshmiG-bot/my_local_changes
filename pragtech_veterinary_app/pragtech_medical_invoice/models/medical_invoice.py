# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, tools, _
from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError, RedirectWarning, ValidationError
from odoo.exceptions import UserError

# Add Invoicing information to the Appointment
class MedicalAppointment (models.Model):
    _name = "medical.appointment"
    _inherit = "medical.appointment"

    no_invoice = fields.Boolean('Invoice exempt', default=True)
    validity_status = fields.Selection([
        ('invoiced', 'Invoiced'),
        ('tobe', 'To be Invoiced')], 'Status', default='tobe', copy=False)
    consultations = fields.Many2one('product.product', 'Consultation Service', domain=[('type', '=', "service")], help="Consultation Services")
    inv_id = fields.Many2one('account.move', 'Invoice', readonly=True)
    pres_id1 = fields.One2many('medical.prescription.order', 'pid1', 'Prescription')

    pres_ids = fields.One2many('medical.prescription.line', 'appointment_id', 'Prescription')
    img_ids = fields.One2many('medical.imaging.test.request', 'appointment_id', 'Imaging')
    lab_ids = fields.One2many('medical.patient.lab.test', 'appointment_id', 'Laboratory')
    sur_ids = fields.One2many('medical.surgery', 'appointment_id', 'Surgery')
    vacc_ids = fields.One2many('medical.vaccination', 'appointment_id', 'Vaccination')

    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    total_amount = fields.Monetary(compute="_compute_total", currency_field="currency_id")

    @api.depends('pres_ids.subtotal')
    def _compute_total(self):
        for rec in self:
            rec.total_amount = sum(line.subtotal for line in rec.pres_ids)
    
    def view_patient_invoice(self):
        imd = self.env['ir.model.data']
        res_id = imd._xmlid_to_res_id('account.view_move_form')
        result = {
            'name': 'Imaging Request',
            'type': 'form',
            'views': [(res_id, 'form')],
            'target': 'new',
            'res_model': 'account.move',
            'type': 'ir.actions.act_window',
        }
        if self.inv_id:
            result['res_id'] = self.inv_id.id
        return result
        
    def print_prescription(self):
        self.ensure_one()
        [data] = self.read()
        if not self.pres_id1:
            raise UserError(_('No Prescription Added.'))
        # departments = self.env['hr.department'].browse(data['depts'])
        datas = {
            'ids': [],
            'model': 'medical.appointment',
            'form': data
        }
        return self.env.ref('pragtech_veterinary_app.prescription_viewreport').report_action(self, data=datas)

    # #     Appointment invoice
    # def create_invoice(self):
    #     invoice_obj = self.env['account.move']
    #     invoice_data = {}
    #     prods_lines = []
    #     inv_id_list = []
    #     for appointment in self:
    #         if appointment.state == 'draft':
    #             raise UserError(_('The appointment is in Draft State. First Confirm it.'))
    #         # if appointment.no_invoice:
    #         #     raise UserError(_('The appointment is invoice exempt.'))
    #         if appointment.validity_status == 'invoiced':
    #             raise UserError(_('Appointments is already invoiced.'))
    #         if appointment.patient.partner_id.id:
    #             if appointment.patient.partner_id.property_account_receivable_id.id:
    #                 invoice_data['partner_id'] = appointment.patient.partner_id.id
    #                 invoice_data['doctor'] = appointment.doctor.name.name
    #                 invoice_data['fiscal_position_id'] = appointment.patient.partner_id.property_account_position_id and appointment.patient.partner_id.property_account_position_id.id or False
    #                 invoice_data['invoice_payment_term_id'] = appointment.patient.partner_id.property_payment_term_id and appointment.patient.partner_id.property_payment_term_id.id or False
    #                 invoice_data['move_type'] = 'out_invoice'
    #             else:
    #                 raise UserError(_('Account is not added for Patient.'))
    #         if appointment.consultations:
    #                 account_id = appointment.consultations.product_tmpl_id.property_account_income_id.id
    #                 if not account_id:
    #                     account_id = appointment.consultations.categ_id.property_account_income_categ_id.id
    #                 if not account_id:
    #                     raise UserError(_('Account is not added for set for Consultation.'))
    #                 prods_lines.append((0, None, {
    #                     'product_id': appointment.consultations.id,
    #                     'name': appointment.consultations.name,
    #                     'quantity': 1,
    #                     # 'account_id':account_id,
    #                     'price_unit': appointment.consultations.lst_price
    #                 }))
    #                 invoice_data['invoice_line_ids'] = prods_lines
    #                 invoice_id = invoice_obj.create(invoice_data)
    #                 inv_id_list.append(invoice_id.id)
    #                 appointment.write({'inv_id': invoice_id.id, 'validity_status': 'invoiced'})
    #
    #         else:
    #             raise UserError(_('No consultation service is connected with the selected appointments'))
    #
    #     imd = self.env['ir.model.data']
    #     res_id = imd._xmlid_to_res_id('account.view_move_tree')
    #     res_id_form = imd._xmlid_to_res_id('account.view_move_form')
    #     result = {
    #         'name': 'Created invoice',
    #         'type': 'list',
    #         'views': [(res_id, 'list'),(res_id_form, 'form')],
    #         'target': 'current',
    #         'res_model': 'account.move',
    #         'type': 'ir.actions.act_window',
    #     }
    #     if inv_id_list:
    #         result['domain'] = "[('id','in',%s)]" % inv_id_list
    #         result['res_id'] = inv_id_list[0]
    #     return result
    # old invoice method commented - new logic below


    # def create_invoice(self):
    #
    #     # VERY IMPORTANT (save UI + inherits data)
    #     self.env.flush_all()
    #
    #     invoice_obj = self.env['account.move']
    #     inv_ids = []
    #
    #     for appointment in self:
    #
    #         # -----------------------------------
    #         # VALIDATION
    #         # -----------------------------------
    #         if appointment.state == 'draft':
    #             raise UserError('Confirm appointment first')
    #
    #         if appointment.validity_status == 'invoiced':
    #             raise UserError('Already invoiced')
    #
    #         partner = appointment.patient.partner_id
    #         if not partner:
    #             raise UserError('Customer missing')
    #
    #         if not appointment.consultations:
    #             raise UserError('Consultation missing')
    #
    #         line_vals = []
    #
    #         # -----------------------------------
    #         # CONSULTATION LINE
    #         # -----------------------------------
    #         consult = appointment.consultations
    #
    #         acc_id = consult.property_account_income_id.id or \
    #                  consult.categ_id.property_account_income_categ_id.id
    #
    #         if not acc_id:
    #             raise UserError('Income account missing for consultation')
    #
    #         line_vals.append((0, 0, {
    #             'product_id': consult.id,
    #             'name': consult.name,
    #             'quantity': 1,
    #             'price_unit': consult.lst_price,
    #             'account_id': acc_id,
    #         }))
    #
    #         # -----------------------------------
    #         # PRESCRIPTION LINES (FINAL SAFE LOGIC)
    #         # -----------------------------------
    #         pres_lines = appointment.pres_ids
    #         # print("haiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii")
    #         # print(pres_lines)
    #         if pres_lines:
    #             # pres_lines('Product line', pres_lines)
    #             for line in pres_lines:
    #                 product = line.medicament.product_medicament_id
    #                 print('Product',product)
    #                 account_id = product.product_tmpl_id.property_account_income_id.id \
    #                              or product.categ_id.property_account_income_categ_id.id
    #
    #                 # # ALWAYS USE TEMPLATE (correct for _inherits)
    #                 # if line.template and line.template.medicament:
    #                 #     product = line.template.medicament.product_medicament_id
    #                 #
    #                 # # fallback (rare case)
    #                 # elif hasattr(line, 'medicament') and line.medicament:
    #                 #     product = line.medicament.product_medicament_id
    #                 #
    #                 # if not product:
    #                 #     # skip only invalid lines
    #                 #     continue
    #
    #                 # acc_id = product.property_account_income_id.id or \
    #                 #          product.categ_id.property_account_income_categ_id.id
    #
    #                 if not account_id:
    #                     raise UserError(f'Income account missing for {product.name}')
    #
    #                 line_vals.append((0, 0, {
    #                     'product_id': product.id,
    #                     'name': product.name,
    #                     # 'name': appointment.medicament.name,
    #                     'quantity': line.quantity or 1,
    #                     'price_unit': product.lst_price,
    #                     'account_id': acc_id,
    #                 }))
    #
    #         # -----------------------------------
    #         # CREATE INVOICE
    #         # -----------------------------------
    #         invoice = invoice_obj.create({
    #             'partner_id': partner.id,
    #             'move_type': 'out_invoice',
    #             'invoice_line_ids': line_vals,
    #         })
    #
    #         # -----------------------------------
    #         # UPDATE APPOINTMENT
    #         # -----------------------------------
    #         appointment.write({
    #             'inv_id': invoice.id,
    #             'validity_status': 'invoiced'
    #         })
    #
    #         inv_ids.append(invoice.id)
    #
    #     return {
    #         'type': 'ir.actions.act_window',
    #         'res_model': 'account.move',
    #         'view_mode': 'form',
    #         'res_id': inv_ids[0] if inv_ids else False,
    #     }

    def create_invoice(self):

        self.env.flush_all()

        invoice_obj = self.env['account.move']
        inv_ids = []

        for appointment in self:

            # -----------------------------------
            # VALIDATION
            # -----------------------------------
            if appointment.state == 'draft':
                raise UserError('Confirm appointment first')

            if appointment.validity_status == 'invoiced':
                raise UserError('Already invoiced')

            partner = appointment.patient.partner_id
            if not partner:
                raise UserError('Customer missing')

            if not appointment.consultations:
                raise UserError('Consultation missing')

            line_vals = []

            # -----------------------------------
            # 1. CONSULTATION
            # -----------------------------------
            consult = appointment.consultations

            consult_acc = consult.property_account_income_id.id or \
                          consult.categ_id.property_account_income_categ_id.id

            if not consult_acc:
                raise UserError('Income account missing for consultation')

            line_vals.append((0, 0, {
                'product_id': consult.id,
                'name': consult.name,
                'quantity': 1,
                'price_unit': consult.lst_price,
                'account_id': consult_acc,
            }))

            # -----------------------------------
            # 2. PRESCRIPTION (FIXED)
            # -----------------------------------
            for line in appointment.pres_ids:

                # SAFE FETCH (IMPORTANT)
                if line.template and line.template.medicament:
                    product = line.template.medicament.product_medicament_id
                else:
                    continue

                account_id = product.property_account_income_id.id or \
                             product.categ_id.property_account_income_categ_id.id

                if not account_id:
                    raise UserError(f'Income account missing for {product.name}')

                line_vals.append((0, 0, {
                    'product_id': product.id,
                    'name': product.name,
                    'quantity': line.quantity or 1,
                    'price_unit': product.lst_price,
                    'account_id': account_id,  # FIXED
                }))

            # -----------------------------------
            # 3. IMAGING (NEW)
            # -----------------------------------
            for img in appointment.img_ids:

                if not img.test_id or not img.test_id.product_id:
                    continue

                product = img.test_id.product_id

                account_id = product.property_account_income_id.id or \
                             product.categ_id.property_account_income_categ_id.id

                if not account_id:
                    raise UserError(f'Account missing for {product.name}')

                line_vals.append((0, 0, {
                    'product_id': product.id,
                    'name': img.test_id.name,
                    'quantity': 1,
                    'price_unit': img.test_price or product.lst_price,
                    'account_id': account_id,
                }))

            # -----------------------------------
            # CREATE INVOICE
            # -----------------------------------
            invoice = invoice_obj.create({
                'partner_id': partner.id,
                'move_type': 'out_invoice',
                'invoice_line_ids': line_vals,
            })

            appointment.write({
                'inv_id': invoice.id,
                'validity_status': 'invoiced'
            })

            inv_ids.append(invoice.id)

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': inv_ids[0] if inv_ids else False,
        }

    def action_cancel(self):
        if self.validity_status == 'invoiced':
            raise ValidationError(_('Can not cancel as invoice is already created.'))
        else:
            super(MedicalAppointment, self).action_cancel()


class MedicalPatientLabTest (models.Model):
    _name = "medical.patient.lab.test"
    _inherit = "medical.patient.lab.test"
    
    no_invoice = fields.Boolean('Invoice exempt', default=True)
    validity_status = fields.Selection([
        ('tobe', 'To be Invoiced'),
        ('invoiced', 'Invoiced')], 'Status', default='tobe', copy=False)
    inv_id = fields.Many2one('account.move', 'Invoice', readonly=True)

    def create_lab_invoice(self):
        invoice_obj = self.env['account.move']

        for lab in self:

            # -----------------------------------
            # VALIDATIONS
            # -----------------------------------
            # if lab.state == 'draft':
            #     raise UserError(_('The lab test is in Draft State. First Confirm it.'))

            # if lab.no_invoice:
            #     raise UserError(_('The lab test is invoice exempt.'))

            if lab.validity_status == 'invoiced':
                raise UserError(_('Lab test is already invoiced.'))

            if not lab.patient_id.partner_id:
                raise UserError(_('Customer not found'))

            #GET APPOINTMENT (IMPORTANT)
            appointment = lab.appointment_id  # make sure this field exists

            # -----------------------------------
            # APPOINTMENT VALIDATION
            # -----------------------------------
            if appointment:
                if appointment.state == 'done':
                    raise UserError(_('Appointment is completed/closed. Please create a new appointment.'))

                if appointment.state == 'cancel':
                    raise UserError(_('Appointment is cancelled. Please create a new appointment.'))

                if appointment.state != 'confirmed':
                    raise UserError(_('Appointment must be confirmed before invoicing'))

                if not appointment.consultations:
                    raise UserError(_('No consultation service is connected with the selected appointments'))

            # -----------------------------------
            # CHECK EXISTING INVOICE
            # -----------------------------------
            if appointment and appointment.inv_id:
                invoice = appointment.inv_id
                # -----------------------------------
                # CHECK INVOICE STATE
                # -----------------------------------
                if invoice.state != 'draft':
                    raise UserError(
                        _('You cannot modify a non-draft invoice. Please cancel/reset it to draft first.'))

            else:
                # CREATE NEW INVOICE
                invoice_vals = {
                    'partner_id': lab.patient_id.partner_id.id,
                    'move_type': 'out_invoice',
                    'invoice_types': 'lab',
                    'doctor': lab.doctor_id.name,
                }

                line_vals = []

                #ADD CONSULTATION LINE
                if appointment and appointment.consultations:
                    product = appointment.consultations

                    account_id = product.product_tmpl_id.property_account_income_id.id \
                                 or product.categ_id.property_account_income_categ_id.id

                    line_vals.append((0, 0, {
                        'product_id': product.id,
                        'name': product.name,
                        'quantity': 1,
                        'price_unit': product.lst_price,
                        'account_id': account_id,
                    }))

                invoice_vals['invoice_line_ids'] = line_vals
                invoice = invoice_obj.create(invoice_vals)

                # LINK APPOINTMENT
                if appointment:
                    appointment.write({
                        'inv_id': invoice.id,
                        'validity_status': 'invoiced'
                    })

            # -----------------------------------
            # ADD LAB LINE
            # -----------------------------------
            if not lab.name.product_id:
                raise UserError(_('No lab product defined'))

            product = lab.name.product_id

            account_id = product.product_tmpl_id.property_account_income_id.id \
                         or product.categ_id.property_account_income_categ_id.id

            if not account_id:
                raise UserError(_('Account is not set for lab product'))

            invoice.write({
                'invoice_line_ids': [(0, 0, {
                    'product_id': product.id,
                    'name': product.name,
                    'quantity': 1,
                    'price_unit': product.lst_price,
                    'account_id': account_id,
                })]
            })

            # UPDATE LAB
            lab.write({
                'inv_id': invoice.id,
                'validity_status': 'invoiced'
            })

        return True
#     
#     def create_lab_invoice(self, cr, uid, ids, context={}):
# 
#         invoice_obj = self.pool.get('account.invoice')
#         test_request_obj = self.pool.get('medical.patient.lab.test')
#         
#         
#         tests = ids
#         logging.debug('tests = %s', repr(tests))
#         
#         pats = []
#         for test_id in tests:
#             #pats.append(test_request_obj.browse(cr, uid, test_id).patient_id)
#             cur_test = test_request_obj.browse(cr, uid, test_id)
#             logging.debug('cur_test = %s; pats = %s', repr(cur_test), repr(pats))
#             pats.append(cur_test.patient_id)
#         
#         logging.debug('pats = %s', repr(pats))
#         
#         if pats.count(pats[0]) == len(pats):
#             invoice_data = {}
#             for test_id in tests:
#                 #test = self.browse(cr, uid, test_id)
#                 test = test_request_obj.browse(cr, uid, test_id)
#                 logging.debug('test = %s', repr(test))
#                 if test.state == "draft":
#                     raise  osv.except_osv(_('UserError'), _('Lab test is in Draft State. First Confirm it.'))
#                 if test.invoice_status == 'invoiced':
#                     if len(tests) > 1:
#                         raise  osv.except_osv(_('UserError'), _('Lab tests is already invoiced'))
#                     else:
#                         raise  osv.except_osv(_('UserError'), _('Lab test already invoiced'))
#                 if test.invoice_status == 'no':
#                     if len(tests) > 1:
#                         raise  osv.except_osv(_('UserError'), _('Lab tests can not be invoiced'))
#                     else:
#                         raise  osv.except_osv(_('UserError'), _('You can not invoice this lab test'))
#         
#             logging.debug('test.patient_id = %s; test.patient_id.id = %s', test.patient_id, test.patient_id.id)
#             if test.patient_id.name.id:
#                 invoice_data['partner_id'] = test.patient_id.name.id
#                 res = self.pool.get('res.partner').address_get(cr, uid, [test.patient_id.name.id], ['contact', 'invoice'])
#                 invoice_data['address_contact_id'] = res['contact']
#                 invoice_data['address_invoice_id'] = res['invoice']
#                 invoice_data['account_id'] = test.patient_id.name.property_account_receivable_id.id
#                 invoice_data['fiscal_position'] = test.patient_id.name.property_account_position_id and test.patient_id.name.property_account_position_id.id or False
#                 invoice_data['payment_term'] = test.patient_id.name.property_payment_term_id and test.patient_id.name.property_payment_term_id.id or False
#         
#             prods_data = {}
#         
#             tests = [ids]
#             logging.debug('tests = %s', repr(tests))
#         
#             for test_id in tests:
#                 test = test_request_obj.browse(cr, uid, test_id)
#                 logging.debug('test.name = %s; test.name.product_id = %s; test.name.product_id.id = %s', test.name, test.name.product_id, test.name.product_id.id)
#         
#                 if prods_data.has_key(test.name.product_id.id):
#                     logging.debug('prods_data = %s; test.name.product_id.id = %s', prods_data, test.name.product_id.id)
#                     prods_data[test.name.product_id.id]['quantity'] += 1
#                 else:
#                     logging.debug('test.name.product_id.id = %s', test.name.product_id.id)
#                     a = test.name.product_id.product_tmpl_id.property_account_income_id.id
#                     if not a:
#                         a = test.name.product_id.categ_id.property_account_income_categ_id.id
#                     prods_data[test.name.product_id.id] = {'product_id':test.name.product_id.id,
#                                     'name':test.name.product_id.name,
#                                     'quantity':1,
#                                     'account_id':a,
#                                     'price_unit':test.name.product_id.lst_price}
#                     logging.debug('prods_data[test.name.product_id.id] = %s', prods_data[test.name.product_id.id])
#         
#             product_lines = []
#             for prod_id, prod_data in prods_data.items():
#                 product_lines.append((0, 0, {'product_id':prod_data['product_id'],
#                         'name':prod_data['name'],
#                         'quantity':prod_data['quantity'],
#                         'account_id':prod_data['account_id'],
#                         'price_unit':prod_data['price_unit']}))
#                 
#             invoice_data['invoice_line_ids'] = product_lines
#             invoice_id = invoice_obj.create(cr, uid, invoice_data)
#             test_request_obj.write(cr, uid, tests[0], {'invoice_status':'invoiced'})
#         
#             return {
#                 'domain': "[('id','=', " + str(invoice_id) + ")]",
#                 'name': 'Create Lab Invoice',
#                 'view_type': 'form',
#                 'view_mode': 'tree,form',
#                 'res_model': 'account.invoice',
#                 'type': 'ir.actions.act_window'
#             }
#         
#         else:
#             raise  osv.except_osv(_('UserError'), _('When multiple lab tests are selected, patient must be the same'))
# 
#     
# 
# labtest()


class PatientPrescriptionOrder (models.Model):

    _name = "medical.prescription.order"
    _inherit = "medical.prescription.order"

    no_invoice = fields.Boolean('Invoice exempt', default=True)
    invoice_status = fields.Selection([
        ('invoiced', 'Invoiced'),
        ('tobe', 'To be Invoiced')], 'Invoice Status', default='tobe')
    inv_id = fields.Many2one('account.move', 'Invoice', readonly=True)

    # def create_invoice(self):
    #     invoice_obj = self.env['account.move']
    #     invoice_data = {}
    #     prods_lines = []
    #     inv_id_list = []
    #     for prescription in self:
    #         if prescription.no_invoice:
    #             raise UserError(_('The Prescription is invoice exempt.'))
    #         if prescription.invoice_status == 'invoiced':
    #             raise UserError(_('Appointments is already invoiced.'))
    #         if prescription.name.partner_id.id:
    #             if prescription.name.partner_id.property_account_receivable_id.id:
    #                 invoice_data['partner_id'] = prescription.name.partner_id.id
    #                 invoice_data['invoice_types'] = 'prescription'
    #                 invoice_data['doctor'] = prescription.doctor.name
    #                 invoice_data[
    #                     'fiscal_position_id'] = prescription.name.partner_id.property_account_position_id and prescription.name.patient.partner_id.property_account_position_id.id or False
    #                 invoice_data[
    #                     'invoice_payment_term_id'] = prescription.name.partner_id.property_payment_term_id and prescription.name.patient.partner_id.property_payment_term_id.id or False
    #                 invoice_data['move_type'] = 'out_invoice'
    #             else:
    #                 raise UserError(_('Account is not added for Patient.'))
    #
    #         if prescription.prescription_line:
    #             for pres_line in prescription.prescription_line:
    #                 account_id = pres_line.medicament.product_medicament_id.product_tmpl_id.property_account_income_id.id
    #                 if not account_id:
    #                     account_id = pres_line.medicament.product_medicament_id.categ_id.property_account_income_categ_id.id
    #                 if not account_id:
    #                     raise UserError(_('Account is not added for test.'))
    #                 prods_lines.append((0, 0, {'product_id': pres_line.medicament.product_medicament_id.id,
    #                                            'name': pres_line.medicament.product_medicament_id.name,
    #                                            'quantity': pres_line.quantity,
    #                                            'account_id': account_id,
    #                                            'price_unit': pres_line.medicament.product_medicament_id.lst_price}))
    #             invoice_data['invoice_line_ids'] = prods_lines
    #             invoice_id = invoice_obj.create(invoice_data)
    #             inv_id_list.append(invoice_id.id)
    #             prescription.write({'inv_id': invoice_id.id, 'invoice_status': 'invoiced'})
    #
    #         else:
    #             raise UserError(_('You need to have at least one prescription item in your invoice'))
    #
    #     imd = self.env['ir.model.data']
    #     res_id = imd._xmlid_to_res_id('account.view_move_tree')
    #     res_id_form = imd._xmlid_to_res_id('account.view_move_form')
    #     result = {
    #         'name': 'Created invoice',
    #         'type': 'list',
    #         'views': [(res_id, 'list'), (res_id_form, 'form')],
    #         'target': 'current',
    #         'res_model': 'account.move',
    #         'type': 'ir.actions.act_window',
    #     }
    #     if inv_id_list:
    #         result['domain'] = "[('id','in',%s)]" % inv_id_list
    #         result['res_id'] = inv_id_list[0]
    #     return result

#     Updated invoice logic based on our req..

    def create_invoice(self):
        invoice_obj = self.env['account.move']

        for prescription in self:

            if prescription.no_invoice:
                raise UserError(_('The Prescription is invoice exempt.'))

            if prescription.invoice_status == 'invoiced':
                raise UserError(_('Already invoiced.'))

            appointment = prescription.pid1

            # if appointment.no_invoice:
            #     raise UserError(_('The appointment is invoice exempt.'))

            # -----------------------------------
            # CHECK APPOINTMENT EXIST
            # -----------------------------------
            if not appointment:
                raise UserError(_('No appointment linked to this prescription.'))

            # -----------------------------------
            # CHECK APPOINTMENT STATE
            # -----------------------------------
            if appointment.state == 'done':
                raise UserError(_('Appointment is completed/closed. Please create a new appointment.'))

            if appointment.state == 'cancel':
                raise UserError(_('Appointment is cancelled. Please create a new appointment.'))

            if appointment.state != 'confirmed':
                raise UserError(_('Appointment must be confirmed before invoicing'))

            # -----------------------------------
            # CHECK CONSULTATION PRODUCT
            # -----------------------------------
            if not appointment.consultations:
                raise UserError(_('No consultation service is connected with the selected appointments'))

            if not prescription.name.partner_id:
                raise UserError(_('Customer not found'))

            # -----------------------------------
            # CASE 1: EXISTING INVOICE
            # -----------------------------------
            if appointment and appointment.inv_id:
                invoice = appointment.inv_id
                # -----------------------------------
                # CHECK INVOICE STATE
                # -----------------------------------
                if invoice.state != 'draft':
                    raise UserError(
                        _('You cannot modify a non-draft invoice. Please cancel/reset it to draft first.'))

            # -----------------------------------
            # CASE 2: NO INVOICE → CREATE NEW
            # -----------------------------------
            else:
                invoice_vals = {
                    'partner_id': prescription.name.partner_id.id,
                    'move_type': 'out_invoice',
                    'invoice_types': 'appointment_prescription',
                    'doctor': prescription.doctor.name,
                }

                line_vals = []

                # ADD APPOINTMENT CONSULTATION LINE
                if appointment and appointment.consultations:

                    product = appointment.consultations

                    account_id = product.product_tmpl_id.property_account_income_id.id \
                                 or product.categ_id.property_account_income_categ_id.id

                    if not account_id:
                        raise UserError(_('No income account for consultation'))

                    line_vals.append((0, 0, {
                        'product_id': product.id,
                        'name': product.name,
                        'quantity': 1,
                        'price_unit': product.lst_price,
                        'account_id': account_id,
                    }))

                # CREATE INVOICE FIRST
                invoice_vals['invoice_line_ids'] = line_vals
                invoice = invoice_obj.create(invoice_vals)

                # LINK TO APPOINTMENT
                if appointment:
                    appointment.write({
                        'inv_id': invoice.id,
                        'validity_status': 'invoiced'
                    })

            # -----------------------------------
            # ADD PRESCRIPTION LINES
            # -----------------------------------
            for pres_line in prescription.prescription_line:

                product = pres_line.medicament.product_medicament_id

                account_id = product.product_tmpl_id.property_account_income_id.id \
                             or product.categ_id.property_account_income_categ_id.id

                if not account_id:
                    raise UserError(_('No income account defined'))

                invoice.write({
                    'invoice_line_ids': [(0, 0, {
                        'product_id': product.id,
                        'name': product.name,
                        'quantity': pres_line.quantity,
                        'price_unit': product.lst_price,
                        'account_id': account_id,
                    })]
                })

            # UPDATE PRESCRIPTION
            prescription.write({
                'inv_id': invoice.id,
                'invoice_status': 'invoiced'
            })

        return True
    
    

class MedicalPrescriptionLine(models.Model):
    _name = "medical.prescription.line"
    _inherit = "medical.prescription.line"

    is_invoiced = fields.Boolean(default=False)

    def action_create_invoice(self):
        self.ensure_one()

        appointment = self.appointment_id

        # -----------------------------------
        # VALIDATIONS
        # -----------------------------------
        if not appointment:
            raise UserError(_('No appointment linked to this prescription.'))

        if appointment.state == 'done':
            raise UserError(_('Appointment is completed/closed.'))

        if appointment.state == 'cancel':
            raise UserError(_('Appointment is cancelled.'))

        if appointment.state != 'confirmed':
            raise UserError(_('Appointment must be confirmed before invoicing'))

        if not appointment.consultations:
            raise UserError(_('No consultation product found'))

        if not self.patient.partner_id:
            raise UserError(_('Customer not found'))

        invoice_obj = self.env['account.move']

        # -----------------------------------
        # EXISTING OR NEW INVOICE
        # -----------------------------------
        if appointment.inv_id:
            invoice = appointment.inv_id

            if invoice.state != 'draft':
                raise UserError(_('Invoice not in draft'))

        else:
            invoice = invoice_obj.create({
                'partner_id': self.patient.partner_id.id,
                'move_type': 'out_invoice',
            })

            appointment.write({'inv_id': invoice.id})

        # -----------------------------------
        # ADD APPOINTMENT LINE (ONLY ONCE)
        # -----------------------------------
        product = appointment.consultations

        already_added = invoice.invoice_line_ids.filtered(
            lambda l: l.product_id == product
        )

        if not already_added:
            account_id = product.property_account_income_id.id or \
                         product.categ_id.property_account_income_categ_id.id

            if not account_id:
                raise UserError(_('No income account for consultation'))

            invoice.write({
                'invoice_line_ids': [(0, 0, {
                    'product_id': product.id,
                    'name': product.name,
                    'quantity': 1,
                    'price_unit': product.lst_price,
                    'account_id': account_id,
                })]
            })

        # -----------------------------------
        # GET ALL LINES USING prescription_id
        # -----------------------------------
        lines = self.search([
            ('prescription_id', '=', self.prescription_id)
        ])

        # -----------------------------------
        # ADD PRESCRIPTION LINES
        # -----------------------------------
        for line in lines:

            product = line.medicament.product_medicament_id

            if not product:
                continue

            account_id = product.property_account_income_id.id or \
                         product.categ_id.property_account_income_categ_id.id

            if not account_id:
                raise UserError(_('No income account for %s') % product.name)

            invoice.write({
                'invoice_line_ids': [(0, 0, {
                    'product_id': product.id,
                    'name': product.name,
                    'quantity': line.quantity,
                    'price_unit': product.lst_price,
                    'account_id': account_id,
                })]
            })

        # -----------------------------------
        # OPEN INVOICE
        # -----------------------------------
        return {
            'type': 'ir.actions.act_window',
            'name': 'Invoice',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': invoice.id,
        }
