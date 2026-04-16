from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class MedicalDoctorVisit(models.Model):
    _name = "medical.doctor.visit"
    _description = "Doctor Visit"
    _order = "id asc"

    name = fields.Many2one('medical.inpatient.registration', 'Registration Code')
    sl_no = fields.Integer('Sl.No', compute='_compute_sl_no', store=False)
    visit_date = fields.Datetime('Date & Timing', default=fields.Datetime.now, required=True)
    doctor_id = fields.Many2one('medical.physician', 'Doctor Name', required=True)
    notable_observation = fields.Text('Notable Observation')
    medicament_ids = fields.One2many('medical.doctor.visit.medicament', 'visit_id', 'Medicaments')

    def _compute_sl_no(self):
        for idx, rec in enumerate(self, start=1):
            rec.sl_no = idx

    def action_add_medicament(self):
        self.ensure_one()
        if not self.id:
            raise ValidationError(_('Please save the Doctor Visit before adding medicaments.'))
        return {
            'name': _('Add Medicaments'),
            'type': 'ir.actions.act_window',
            'res_model': 'medical.doctor.visit.medicament.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_visit_id': self.id,
            }
        }


class MedicalDoctorVisitMedicament(models.Model):
    _name = "medical.doctor.visit.medicament"
    _description = "Doctor Visit Medicament"

    visit_id = fields.Many2one('medical.doctor.visit', 'Visit', ondelete='cascade')
    medicament_id = fields.Many2one('medical.medicament', 'Medicament', required=True)
    dose = fields.Float('Dose')
    dose_unit_id = fields.Many2one('medical.dose.unit', 'Dose Unit')
    frequency = fields.Many2one('medical.medication.dosage', 'Frequency')
    frequency_unit = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days'),
        ('weeks', 'Weeks'),
        ('wr', 'When Required'),
    ], 'Frequency Unit')


class MedicalDoctorVisitMedicamentWizard(models.TransientModel):
    _name = "medical.doctor.visit.medicament.wizard"
    _description = "Add Doctor Visit Medicaments"

    visit_id = fields.Many2one('medical.doctor.visit', 'Visit', required=True)
    line_ids = fields.One2many(
        'medical.doctor.visit.medicament.wizard.line',
        'wizard_id',
        'Medicaments'
    )

    def action_confirm(self):
        self.ensure_one()
        if not self.line_ids:
            raise ValidationError(_('Please add at least one medicament line.'))
        vals_list = []
        for line in self.line_ids:
            vals_list.append({
                'visit_id': self.visit_id.id,
                'medicament_id': line.medicament_id.id,
                'dose': line.dose,
                'dose_unit_id': line.dose_unit_id.id,
                'frequency': line.frequency.id if line.frequency else False,
                'frequency_unit': line.frequency_unit,
            })
        self.env['medical.doctor.visit.medicament'].create(vals_list)
        return {'type': 'ir.actions.act_window_close'}


class MedicalDoctorVisitMedicamentWizardLine(models.TransientModel):
    _name = "medical.doctor.visit.medicament.wizard.line"
    _description = "Add Doctor Visit Medicament Line"

    wizard_id = fields.Many2one(
        'medical.doctor.visit.medicament.wizard',
        'Wizard',
        required=True,
        ondelete='cascade'
    )
    medicament_id = fields.Many2one('medical.medicament', 'Medicament', required=True)
    dose = fields.Float('Dose')
    dose_unit_id = fields.Many2one('medical.dose.unit', 'Dose Unit')
    frequency = fields.Many2one('medical.medication.dosage', 'Frequency')
    frequency_unit = fields.Selection([
        ('seconds', 'Seconds'),
        ('minutes', 'Minutes'),
        ('hours', 'Hours'),
        ('days', 'Days'),
        ('weeks', 'Weeks'),
        ('wr', 'When Required'),
    ], 'Frequency Unit')


class MedicalInpatientRegistration(models.Model):
    _inherit = "medical.inpatient.registration"

    doctor_visit_ids = fields.One2many('medical.doctor.visit', 'name', 'Doctor Visits')
    bed = fields.Many2one('medical.hospital.bed', 'Hospital Bed', required=False)

    def registration_confirm(self):
        for reservation in self:
            if not reservation.bed:
                raise ValidationError(_('Please select a Hospital Bed before confirming the inpatient registration.'))
        return super(MedicalInpatientRegistration, self).registration_confirm()


class MedicalAppointment(models.Model):
    _inherit = "medical.appointment"

    create_admission = fields.Boolean(
        'Create Inpatient Admission',
        help="Check to create an inpatient registration on confirmation"
    )
    admission_type = fields.Selection([
        ('routine', 'Routine'),
        ('maternity', 'Maternity'),
        ('elective', 'Elective'),
        ('urgent', 'Urgent'),
        ('emergency', 'Emergency'),
    ], 'Admission Type')
    @api.onchange('create_admission')
    def _onchange_create_admission(self):
        if not self.create_admission:
            self.admission_type = False

    def action_confirm(self):
        res = super(MedicalAppointment, self).action_confirm()
        for rec in self:
            if rec.create_admission and rec.admission_type:
                inpatient_vals = {
                    'patient': rec.patient.id,
                    'admission_type': rec.admission_type,
                    'hospitalization_date': rec.appointment_sdate or fields.Datetime.now(),
                    'discharge_date': rec.appointment_edate or rec.appointment_sdate or fields.Datetime.now(),
                    'diet_vegetarian': 'vegetarian',
                }
                inpatient = self.env['medical.inpatient.registration'].create(inpatient_vals)
                rec.inpatient_registration_code = inpatient.id
        return res


# -*- coding: utf-8 -*-
# from odoo import api, fields, models, _
# from odoo.exceptions import ValidationError


# class MedicalDoctorVisit(models.Model):
#     _name = "medical.doctor.visit"
#     _description = "Doctor Visit"
#     _order = "id asc"

#     name = fields.Many2one('medical.inpatient.registration', 'Registration Code')
#     sl_no = fields.Integer('Sl.No', compute='_compute_sl_no', store=False)
#     visit_date = fields.Datetime('Date & Timing', default=fields.Datetime.now, required=True)
#     doctor_id = fields.Many2one('medical.physician', 'Doctor Name', required=True)
#     notable_observation = fields.Text('Notable Observation')
#     medicament_ids = fields.One2many('medical.doctor.visit.medicament', 'visit_id', 'Medicaments')

#     def _compute_sl_no(self):
#         for idx, rec in enumerate(self, start=1):
#             rec.sl_no = idx

#     def action_add_medicament(self):
#         return {
#             'name': _('Add Medicament'),
#             'type': 'ir.actions.act_window',
#             'res_model': 'medical.doctor.visit.medicament.wizard',
#             'view_mode': 'form',
#             'target': 'new',
#             'context': {
#                 'default_visit_id': self.id,
#             }
#         }


# class MedicalDoctorVisitMedicament(models.Model):
#     _name = "medical.doctor.visit.medicament"
#     _description = "Doctor Visit Medicament"

#     visit_id = fields.Many2one('medical.doctor.visit', 'Visit', ondelete='cascade')
#     medicament_id = fields.Many2one('medical.medicament', 'Medicament', required=True)
#     dose = fields.Float('Dose')
#     dose_unit_id = fields.Many2one('medical.dose.unit', 'Dose Unit')
#     frequency = fields.Many2one('medical.medication.dosage', 'Frequency')
#     frequency_unit = fields.Selection([
#         ('seconds', 'Seconds'),
#         ('minutes', 'Minutes'),
#         ('hours', 'Hours'),
#         ('days', 'Days'),
#         ('weeks', 'Weeks'),
#         ('wr', 'When Required'),
#     ], 'Frequency Unit')


# class MedicalDoctorVisitMedicamentWizard(models.TransientModel):
#     _name = "medical.doctor.visit.medicament.wizard"
#     _description = "Add Medicament Wizard"

#     visit_id = fields.Many2one('medical.doctor.visit', 'Visit')
#     medicament_id = fields.Many2one('medical.medicament', 'Medicament', required=True)
#     dose = fields.Float('Dose')
#     dose_unit_id = fields.Many2one('medical.dose.unit', 'Dose Unit')
#     frequency = fields.Many2one('medical.medication.dosage', 'Frequency')
#     frequency_unit = fields.Selection([
#         ('seconds', 'Seconds'),
#         ('minutes', 'Minutes'),
#         ('hours', 'Hours'),
#         ('days', 'Days'),
#         ('weeks', 'Weeks'),
#         ('wr', 'When Required'),
#     ], 'Frequency Unit')

#     def action_confirm(self):
#         self.env['medical.doctor.visit.medicament'].create({
#             'visit_id': self.visit_id.id,
#             'medicament_id': self.medicament_id.id,
#             'dose': self.dose,
#             'dose_unit_id': self.dose_unit_id.id,
#             'frequency': self.frequency.id if self.frequency else False,
#             'frequency_unit': self.frequency_unit,
#         })
#         return {'type': 'ir.actions.act_window_close'}


# class MedicalInpatientRegistration(models.Model):
#     _inherit = "medical.inpatient.registration"

#     doctor_visit_ids = fields.One2many('medical.doctor.visit', 'name', 'Doctor Visits')
#     bed = fields.Many2one('medical.hospital.bed', 'Hospital Bed', required=False)

#     def registration_confirm(self):
#         for reservation in self:
#             if not reservation.bed:
#                 raise ValidationError(_('Please select a Hospital Bed before confirming the inpatient registration.'))
#         return super(MedicalInpatientRegistration, self).registration_confirm()


# class MedicalAppointment(models.Model):
#     _inherit = "medical.appointment"

#     create_admission = fields.Boolean(
#         'Create Inpatient Admission',
#         help="Check to create an inpatient registration on confirmation"
#     )
#     admission_type = fields.Selection([
#         ('routine', 'Routine'),
#         ('maternity', 'Maternity'),
#         ('elective', 'Elective'),
#         ('urgent', 'Urgent'),
#         ('emergency', 'Emergency'),
#     ], 'Admission Type')
#     @api.onchange('create_admission')
#     def _onchange_create_admission(self):
#         if not self.create_admission:
#             self.admission_type = False

#     def action_confirm(self):
#         res = super(MedicalAppointment, self).action_confirm()
#         for rec in self:
#             if rec.create_admission and rec.admission_type:
#                 inpatient_vals = {
#                     'patient': rec.patient.id,
#                     'admission_type': rec.admission_type,
#                     'hospitalization_date': rec.appointment_sdate or fields.Datetime.now(),
#                     'discharge_date': rec.appointment_edate or rec.appointment_sdate or fields.Datetime.now(),
#                     'diet_vegetarian': 'vegetarian',
#                 }
#                 inpatient = self.env['medical.inpatient.registration'].create(inpatient_vals)
#                 rec.inpatient_registration_code = inpatient.id
#         return res



# # -*- coding: utf-8 -*-
# from odoo import api, fields, models, _
# from odoo.exceptions import ValidationError


# class MedicalDoctorVisit(models.Model):
#     _name = "medical.doctor.visit"
#     _description = "Doctor Visit"
#     _order = "id asc"

#     name = fields.Many2one('medical.inpatient.registration', 'Registration Code')
#     sl_no = fields.Integer('Sl.No', compute='_compute_sl_no', store=False)
#     visit_date = fields.Datetime('Date & Timing', default=fields.Datetime.now, required=True)
#     doctor_id = fields.Many2one('medical.physician', 'Doctor Name', required=True)
#     notable_observation = fields.Text('Notable Observation')
#     medicament_ids = fields.One2many('medical.doctor.visit.medicament', 'visit_id', 'Medicaments')

#     def _compute_sl_no(self):
#         for idx, rec in enumerate(self, start=1):
#             rec.sl_no = idx

#     def action_add_medicament(self):
#         return {
#             'name': _('Add Medicament'),
#             'type': 'ir.actions.act_window',
#             'res_model': 'medical.doctor.visit.medicament.wizard',
#             'view_mode': 'form',
#             'target': 'new',
#             'context': {
#                 'default_visit_id': self.id,
#             }
#         }


# class MedicalDoctorVisitMedicament(models.Model):
#     _name = "medical.doctor.visit.medicament"
#     _description = "Doctor Visit Medicament"

#     visit_id = fields.Many2one('medical.doctor.visit', 'Visit', ondelete='cascade')
#     medicament_id = fields.Many2one('medical.medicament', 'Medicament', required=True)
#     dose = fields.Float('Dose')
#     dose_unit_id = fields.Many2one('medical.dose.unit', 'Dose Unit')
#     frequency = fields.Many2one('medical.medication.dosage', 'Frequency')
#     frequency_unit = fields.Selection([
#         ('seconds', 'Seconds'),
#         ('minutes', 'Minutes'),
#         ('hours', 'Hours'),
#         ('days', 'Days'),
#         ('weeks', 'Weeks'),
#         ('wr', 'When Required'),
#     ], 'Frequency Unit')


# class MedicalDoctorVisitMedicamentWizard(models.TransientModel):
#     _name = "medical.doctor.visit.medicament.wizard"
#     _description = "Add Medicament Wizard"

#     visit_id = fields.Many2one('medical.doctor.visit', 'Visit')
#     medicament_id = fields.Many2one('medical.medicament', 'Medicament', required=True)
#     dose = fields.Float('Dose')
#     dose_unit_id = fields.Many2one('medical.dose.unit', 'Dose Unit')
#     frequency = fields.Many2one('medical.medication.dosage', 'Frequency')
#     frequency_unit = fields.Selection([
#         ('seconds', 'Seconds'),
#         ('minutes', 'Minutes'),
#         ('hours', 'Hours'),
#         ('days', 'Days'),
#         ('weeks', 'Weeks'),
#         ('wr', 'When Required'),
#     ], 'Frequency Unit')

#     def action_confirm(self):
#         self.env['medical.doctor.visit.medicament'].create({
#             'visit_id': self.visit_id.id,
#             'medicament_id': self.medicament_id.id,
#             'dose': self.dose,
#             'dose_unit_id': self.dose_unit_id.id,
#             'frequency': self.frequency.id if self.frequency else False,
#             'frequency_unit': self.frequency_unit,
#         })
#         return {'type': 'ir.actions.act_window_close'}


# class MedicalInpatientRegistration(models.Model):
#     _inherit = "medical.inpatient.registration"

#     doctor_visit_ids = fields.One2many('medical.doctor.visit', 'name', 'Doctor Visits')


# class MedicalAppointment(models.Model):
#     _inherit = "medical.appointment"

#     create_admission = fields.Boolean(
#         'Create Inpatient Admission',
#         help="Check to create an inpatient registration on confirmation"
#     )
#     admission_type = fields.Selection([
#         ('routine', 'Routine'),
#         ('maternity', 'Maternity'),
#         ('elective', 'Elective'),
#         ('urgent', 'Urgent'),
#         ('emergency', 'Emergency'),
#     ], 'Admission Type')
#     admission_bed_id = fields.Many2one(
#         'medical.hospital.bed',
#         'Hospital Bed',
#         domain=[('state', '=', 'free')],
#         help="Bed to reserve for the inpatient admission created from this appointment"
#     )

#     @api.onchange('create_admission')
#     def _onchange_create_admission(self):
#         if not self.create_admission:
#             self.admission_type = False
#             self.admission_bed_id = False

#     def action_confirm(self):
#         res = super(MedicalAppointment, self).action_confirm()
#         for rec in self:
#             if rec.create_admission and rec.admission_type:
#                 if not rec.admission_bed_id:
#                     raise ValidationError(_('Please select a Hospital Bed before creating an inpatient admission.'))
#                 inpatient_vals = {
#                     'patient': rec.patient.id,
#                     'admission_type': rec.admission_type,
#                     'bed': rec.admission_bed_id.id,
#                     'hospitalization_date': rec.appointment_sdate or fields.Datetime.now(),
#                     'discharge_date': rec.appointment_edate or rec.appointment_sdate or fields.Datetime.now(),
#                     'diet_vegetarian': 'vegetarian',
#                 }
#                 inpatient = self.env['medical.inpatient.registration'].create(inpatient_vals)
#                 rec.inpatient_registration_code = inpatient.id
#         return res
