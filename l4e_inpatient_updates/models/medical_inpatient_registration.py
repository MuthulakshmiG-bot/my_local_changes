# -*- coding: utf-8 -*-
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
    medicament_ids = fields.One2many(
        related='visit_id.medicament_ids',
        string='Medicaments',
        readonly=False,
    )

    def action_confirm(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'type': 'success',
                'sticky': False,
                'message': _('Medicaments saved.'),
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }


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

class MedicalImagingTestRequest(models.Model):
    _inherit = "medical.imaging.test.request"

    report_file = fields.Binary('Report File', attachment=True)
    report_filename = fields.Char('Report Filename')


class MedicalPatientLabTest(models.Model):
    _inherit = "medical.patient.lab.test"

    report_file = fields.Binary('Report File', attachment=True)
    report_filename = fields.Char('Report Filename')
    price = fields.Float(
        string="Price",
        related="name.product_id.lst_price",
        store=True,
        readonly=True
    )