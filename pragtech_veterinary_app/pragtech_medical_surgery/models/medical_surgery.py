# coding=utf-8

#    Copyright (C) 2008-2010  Luis Falcon

#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.

#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.

#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.


from odoo import api, fields, models, tools, _
from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError, RedirectWarning, ValidationError


class medical_rcri(models.Model):
    _name = "medical.rcri"
    _description = "Revised Cardiac Risk Index"

    patient_id = fields.Many2one('medical.patient', 'Patient', required=True, )
    #         name = fields.Char('name',)
    rcri_date = fields.Datetime('RCRI Date', default=fields.Datetime.now)
    surgeon = fields.Many2one('medical.physician', 'Health professional',
                              help="Health professional/Cardiologist who signed the assesment RCRI")
    rcri_high_risk_surgery = fields.Boolean('High Risk surgery',
                                            help='Includes andy suprainguinal vascular, intraperitoneal, or intrathoracic procedures')
    rcri_ischemic_history = fields.Boolean('History of ischemic heart disease',
                                           help='history of MI or a positive exercise test, current complaint of chest pain considered to be secondary to myocardial \
        ischemia, use of nitrate therapy, or ECG with pathological Q waves; do not count prior coronary revascularization procedure \
        unless one of the other criteria for ischemic heart disease is present')
    rcri_congestive_history = fields.Boolean('History of congestive heart disease', )
    rcri_diabetes_history = fields.Boolean('Preoperative Diabetes',
                                           help="Diabetes Mellitus requiring treatment with Insulin")
    rcri_cerebrovascular_history = fields.Boolean('History of Cerebrovascular disease', )
    rcri_kidney_history = fields.Boolean('Preoperative Kidney disease',
                                         help='Preoperative serum creatinine >2.0 mg/dL (177 mol/L)')
    rcri_total = fields.Integer('Score',
                                help='Points 0: Class I Very Low (0.4% complications)\n'
                                     'Points 1: Class II Low (0.9% complications)\n'
                                     'Points 2: Class III Moderate (6.6% complications)\n'
                                     'Points 3 or more : Class IV High (>11% complications)')
    rcri_class = fields.Selection([
        ('I', 'I'),
        ('II', 'II'),
        ('III', 'III'),
        ('IV', 'IV'),
    ], 'RCRI Class', default='I')

    @api.onchange('rcri_high_risk_surgery', 'rcri_ischemic_history', 'rcri_congestive_history', 'rcri_diabetes_history',
                  'rcri_kidney_history', 'rcri_cerebrovascular_history')
    def onchange_of_rcri_total(self):
        total = 0
        rcri_class = None
        if self.rcri_high_risk_surgery:
            total += 1
        if self.rcri_ischemic_history:
            total += 1
        if self.rcri_congestive_history:
            total += 1
        if self.rcri_diabetes_history:
            total += 1
        if self.rcri_kidney_history:
            total += 1
        if self.rcri_cerebrovascular_history:
            total += 1
        if total == 0:
            rcri_class = 'I'
        if total == 1:
            rcri_class = 'II'
        if total == 2:
            rcri_class = 'III'
        if (total > 2):
            rcri_class = 'IV'
        self.rcri_total = total
        self.rcri_class = rcri_class


#     def name_get(self, cr, uid, ids, context):
#         res = []
#         if not len(ids):
#             return res
#         for r in self.read(cr, uid, ids, ['rcri_total','rcri_class']):
#             addr = 'Points: '
#             addr += str(r['rcri_total'] or '')
#             addr += '  (Class'
#             addr += (r['rcri_class'] or '') + ')'
#             res.append((r['id'], addr))
#              
#         return res


class surgery(models.Model):
    _name = "medical.surgery"
    _description = "Surgery"

    def surgery_duration(self):
        def compute_age_from_dates(surgery_end, surgery_date):
            now = datetime.now()
            if (surgery_end and surgery_date):
                dob = datetime.strptime(str(surgery_end), '%Y-%m-%d %H:%M:%S')
                surgery_date = datetime.strptime(str(surgery_date), '%Y-%m-%d %H:%M:%S')
                delta = relativedelta(dob, surgery_date)
                years_months_days = str(delta.days * 24 + delta.hours) + "h " + str(delta.months) + "m "
            else:
                years_months_days = "No Start/End !"

            return years_months_days

        result = {}
        for patient_data in self:
            result[patient_data.id] = compute_age_from_dates(patient_data.surgery_end_date, patient_data.date)
            surgery_length = compute_age_from_dates(patient_data.surgery_end_date, patient_data.date)
        self.surgery_length = surgery_length
        return result

    # @api.depends('patient_id.dob', 'date')
    # def _patient_age(self):
    #     def compute_age_from_dates(patient_dob, surgery_date):
    #         now = datetime.now()
    #         if (patient_dob):
    #             dob = datetime.strptime(str(patient_dob), '%Y-%m-%d')
    #         #                 if (surgery_date):
    #         #                     surgery_date=datetime.today().strptime(str(surgery_date),'%Y-%m-%d')
    #         #                     delta=relativedelta (surgery_date, dob)
    #         #                     years_months_days = str(delta.years) +"y "+ str(delta.months) +"m "+ str(delta.days)+"d"
    #         #                 else:
    #         #                     years_months_days = "No Surgery Date !"

    #         else:
    #             years_months_days = "No DoB !"
    #             return years_months_days

        # result = {}

        # for patient_data in self:
        #     result[patient_data.id] = compute_age_from_dates(patient_data.patient_id.dob, patient_data.date)
        #     year = compute_age_from_dates(patient_data.patient_id.dob, patient_data.date)
        # self.surgery_age = year
    surgery_id = fields.Char("Surgery Id", readonly=True)
    patient_id = fields.Many2one('medical.patient', 'Patient', related='appointment_id.patient', store=True)
    name = fields.Char('Code', help="Health Center Unique code")
    pathology = fields.Many2one('medical.pathology', 'Base condition', help="Base Condition / Reason")
    classification = fields.Selection([
        ('o', 'Optional'),
        ('r', 'Required'),
        ('u', 'Urgent'),
        ('e', 'Emergency'),
    ], 'Surgery Classification', index=True)
    surgeon = fields.Many2one('medical.physician', 'Surgeon', related='appointment_id.doctor', store=True, help="Surgeon who did the procedure")
    date = fields.Datetime('Date of the surgery', default=fields.Datetime.now)
    surgery_end_date = fields.Datetime('End of the surgery')
    # start_datetime = fields.Datetime(string='Start time')
    # end_datetime = fields.Datetime(string='End time')
    # surgery_length = fields.Char(compute='surgery_duration', string='Duration', help='Patient age at the moment of the surgery. Can be estimative')
    surgery_length = fields.Float(string='Duration (Hours)', compute='_compute_duration', store=True)
    surgery_length_display = fields.Char(string='Surgery Duration', compute='_compute_duration_display')
    surgery_age = fields.Char(related='patient_id.age', string='Patient Age',
                              help='Patient age at the moment of the surgery. Can be estimative')
    #         'age'= fields.Char ('Patient age',size=3,help='Patient age at the moment of the surgery. Can be estimative')
    description = fields.Char('Description', size=128)
    extra_info = fields.Text('Details/Incidents')
    anesthesia_report = fields.Text('Anesthesia Report')
    operating_room = fields.Many2one('medical.hospital.oprating.room', 'Operating Room')
    procedures = fields.One2many('medical.operation', 'name', 'Procedures',
                                 help="List of the procedures in the surgery. Please enter the first one as the main procedure")
    anesthetist = fields.Many2one('medical.physician', 'Anesthetist', help="Anesthetist in charge")
    signed_by = fields.Many2one('medical.physician', 'Signed by',
                                help="Health Professional that signed this surgery document")
    preop_asa = fields.Selection([
        ('ps1', 'PS 1 : Normal healthy patient'),
        ('ps2', 'PS 2 : Patients with mild systemic disease'),
        ('ps3', 'PS 3 : Patients with severe systemic disease'),
        ('ps4', 'PS 4 : Patients with severe systemic disease that is'
                ' a constant threat to life '),
        ('ps5', 'PS 5 : Moribund patients who are not expected to'
                ' survive without the operation'),
        ('ps6', 'PS 6 : A declared brain-dead patient who organs are'
                ' being removed for donor purposes'),
    ], 'ASA PS', help="ASA pre-operative Physical Status", )

    preop_mallampati = fields.Selection([
        ('Class 1', 'Class 1: Full visibility of tonsils, uvula and soft '
                    'palate'),
        ('Class 2', 'Class 2: Visibility of hard and soft palate, '
                    'upper portion of tonsils and uvula'),
        ('Class 3', 'Class 3: Soft and hard palate and base of the uvula are '
                    'visible'),
        ('Class 4', 'Class 4: Only Hard Palate visible')
    ], 'Mallampati Score')

    preop_bleeding_risk = fields.Boolean('Risk of Massive bleeding',
                                         help="Check this box if patient has a risk of loosing more than 500 "
                                              "ml in adults of over 7ml/kg in infants. If so, make sure that "
                                              "intravenous access and fluids are available")
    preop_oximeter = fields.Boolean('Pulse Oximeter in place',
                                    help="Check this box when verified the pulse oximeter is in place "
                                         "and functioning")
    preop_site_marking = fields.Boolean('Surgical Site Marking',
                                        help="The surgeon has marked the surgical incision")
    preop_antibiotics = fields.Boolean('Antibiotic Prophylaxis',
                                       help="Prophylactic antibiotic treatment within the last 60 minutes")
    preop_sterility = fields.Boolean('Sterility confirmed',
                                     help="Nursing team has confirmed sterility of the devices and room")
    preop_rcri = fields.Many2one('medical.rcri', 'RCRI',
                                 help='Patient Revised Cardiac Risk Index\n'
                                      'Points 0: Class I Very Low (0.4% complications)\n'
                                      'Points 1: Class II Low (0.9% complications)\n'
                                      'Points 2: Class III Moderate (6.6% complications)\n'
                                      'Points 3 or more : Class IV High (>11% complications)')
    state = fields.Selection([
        ('in_progress', 'In progress'),
        ('done', 'Done'),
    ], 'State', readonly=True, default='in_progress')
    
    validity_status = fields.Selection([
        ('invoiced', 'Invoiced'),
        ('tobe', 'To be Invoiced')], 'Status', default='tobe', copy=False, readonly=True)
    
    inv_id = fields.Many2one('account.move', 'Invoice', readonly=True)
    surgery_product_id = fields.Many2one('product.product', 'Surgery Service', domain=[('is_surgery', '=', True)],
                                    help="Surgery Services")
    appointment_id = fields.Many2one('medical.appointment', 'Appointment')

    @api.onchange('appointment_id')
    def _onchange_appointment_id(self):
        for rec in self:
            if rec.appointment_id:
                # Patient
                rec.patient_id = rec.appointment_id.patient
                # Surgeon (Doctor)
                rec.surgeon = rec.appointment_id.doctor

    @api.constrains('appointment_id')
    def _check_appointment_patient(self):
        for rec in self:
            if rec.appointment_id and rec.patient_id:
                if rec.patient_id != rec.appointment_id.patient:
                    raise ValidationError("Patient must match Appointment")
    
    @api.model_create_multi    
    def create(self, vals):
        seq = self.env['ir.sequence'].sudo().next_by_code('medical.surgery')
        res = super(surgery, self).create(vals)
        res.surgery_id = seq
        return res  
    
    # def create_invoice(self):
    #     invoice_obj = self.env['account.move']
    #     invoice_data = {}
    #     prods_lines = []
    #     inv_id_list = []
    #     surgery_product = self.env['product.product'].search([('is_surgery', '=', True)])
    #     for surgery in self:
    #         # if surgery.no_invoice:
    #         #     raise UserError(_('The surgery is invoice exempt.'))
    #         if surgery.validity_status == 'invoiced':
    #             raise UserError(_('surgery is already invoiced.'))
    #         if surgery.patient_id.partner_id.id:
    #             if surgery.patient_id.partner_id.property_account_receivable_id.id:
    #                 invoice_data['partner_id'] = surgery.patient_id.partner_id.id
    #                 invoice_data['doctor'] = surgery.surgeon.name
    #                 invoice_data['invoice_types'] = 'surgery'
    #                 invoice_data['fiscal_position_id'] = surgery.patient_id.partner_id.property_account_position_id and surgery.patient_id.name.property_account_position_id.id or False
    #                 invoice_data['invoice_payment_term_id'] = surgery.patient_id.partner_id.property_payment_term_id and surgery.patient_id.name.property_payment_term_id.id or False
    #                 invoice_data['move_type'] = 'out_invoice'
    #             else:
    #                 raise UserError(_('Account is not added for Patient.'))
    #
    #         if surgery_product:
    #             account_id = surgery_product.product_tmpl_id.property_account_income_id.id
    #             if not account_id:
    #                 account_id = surgery_product.categ_id.property_account_income_categ_id.id
    #             if not account_id:
    #                 raise UserError(_('Account is not added for set for sugery.'))
    #             prods_lines.append((0, None, {
    #                 'product_id': surgery_product.id,
    #                 'name': surgery_product.name,
    #                 'quantity': 1,
    #                 'account_id': account_id,
    #                 'price_unit': surgery_product.lst_price}))
    #             invoice_data['invoice_line_ids'] = prods_lines
    #
    #             invoice_id = invoice_obj.create(invoice_data)
    #             inv_id_list.append(invoice_id.id)
    #             surgery.write({'inv_id': invoice_id.id, 'validity_status': 'invoiced'})
    #         else:
    #             raise UserError(_('No admission type service is connected with the selected appointments'))
    #     result = {
    #         'name': 'Created invoice',
    #         'type': 'list',
    #         'views': [(self.env.ref('account.view_move_tree').id, 'list'), (self.env.ref('account.view_move_form').id, 'form')],
    #         'target': 'current',
    #         'res_model': 'account.move',
    #         'type': 'ir.actions.act_window',
    #     }
    #     if inv_id_list:
    #         result['domain'] = "[('id','in',%s)]" % inv_id_list
    #         result['res_id'] = inv_id_list[0]
    #     return result

    def create_invoice(self):
        invoice_obj = self.env['account.move']

        for surgery in self:

            # -----------------------------------
            # VALIDATIONS
            # -----------------------------------
            if surgery.validity_status == 'invoiced':
                raise UserError(_('Surgery is already invoiced.'))

            if not surgery.patient_id.partner_id:
                raise UserError(_('Customer not found'))

            if not surgery.surgery_product_id:
                raise UserError(_('Please set Surgery Product'))

            product = surgery.surgery_product_id

            # -----------------------------------
            # FIX ACCOUNT ISSUE
            # -----------------------------------
            account_id = product.product_tmpl_id.property_account_income_id.id \
                         or product.categ_id.property_account_income_categ_id.id

            if not account_id:
                raise UserError(_('Please configure income account in product or category'))

            # -----------------------------------
            # GET APPOINTMENT (OPTIONAL LINK)
            # -----------------------------------
            appointment = getattr(surgery, 'appointment_id', False)
            # -----------------------------------
            # APPOINTMENT STATE VALIDATION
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
                    'partner_id': surgery.patient_id.partner_id.id,
                    'move_type': 'out_invoice',
                    'invoice_types': 'surgery',
                    'doctor': surgery.surgeon.name,
                }

                line_vals = []

                # ADD CONSULTATION LINE
                if appointment and appointment.consultations:
                    consult_product = appointment.consultations

                    consult_account = consult_product.product_tmpl_id.property_account_income_id.id \
                                      or consult_product.categ_id.property_account_income_categ_id.id

                    line_vals.append((0, 0, {
                        'product_id': consult_product.id,
                        'name': consult_product.name,
                        'quantity': 1,
                        'price_unit': consult_product.lst_price,
                        'account_id': consult_account,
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
            # ADD SURGERY LINE
            # -----------------------------------
            invoice.write({
                'invoice_line_ids': [(0, 0, {
                    'product_id': product.id,
                    'name': product.name,
                    'quantity': 1,
                    'price_unit': product.lst_price,
                    'account_id': account_id,
                })]
            })

            # UPDATE SURGERY
            surgery.write({
                'inv_id': invoice.id,
                'validity_status': 'invoiced'
            })

        return True

    def view_patient_invoice(self):
        result = {
            'name': 'Surgery Invoice',
            'type': 'form',
            'views': [(self.env.ref('account.view_move_form').id, 'form')],
            'target': 'current',
            'res_model': 'account.move',
            'type': 'ir.actions.act_window',
        }
        if self.inv_id:
            result['res_id'] = self.inv_id.id
        return result


    def done(self):
        self.write({'state': 'done'})
        return True
    
    
    @api.depends('date', 'surgery_end_date')
    def _compute_duration(self):
        for record in self:
            if record.date and record.surgery_end_date:
                date = fields.Datetime.from_string(record.date)
                surgery_end_date = fields.Datetime.from_string(record.surgery_end_date)
                time_delta = surgery_end_date - date
                total_seconds = time_delta.total_seconds()
                record.surgery_length = total_seconds / 3600.0
            else:
                record.surgery_length = 0.0
    @api.depends('surgery_length')
    def _compute_duration_display(self):
        for record in self:
            if record.surgery_length:
                hours = int(record.surgery_length)
                minutes = int((record.surgery_length * 60) % 60)
                record.surgery_length_display = f"{hours} hours, {minutes} minutes"
            else:
                record.surgery_length_display = "0 hours, 0 minutes"  


# Add to the Medical patient_data class (medical.patient) the surgery field.

class medical_patient(models.Model):
    _name = "medical.patient"
    _inherit = "medical.patient"

    surgery_ids = fields.One2many('medical.surgery', 'patient_id', 'Surgeries')


#         'surgery' : fields.many2many ('medical.surgery', 'patient_surgery_rel','patient_id','surgery_id', 'Surgeries')


class medical_operation(models.Model):
    _name = "medical.operation"

    name = fields.Many2one('medical.surgery', 'Surgery')
    procedure = fields.Many2one('medical.procedure', 'Code',
                                help="Procedure Code, for example ICD-10-PCS Code 7-character string")
    notes = fields.Text('Notes')
