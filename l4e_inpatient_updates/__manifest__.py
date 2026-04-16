# -*- coding: utf-8 -*-
{
    'name': 'Inpatient Doctor Visit & Appointment Admission',
    'version': '16.0.1.0.0',
    'category': 'Medical',
    'summary': 'Adds Doctor Visit tab to Inpatient and Admission creation from Appointment',
    'description': """
        Features:
        - Appointment form: checkbox to create inpatient admission, shows admission_type when checked
        - On appointment confirm: auto-creates inpatient registration record
        - Inpatient form: new 'Doctor Visit' tab with Sl.No, Date & Timing, Doctor Name, Notable Observation, Medicament button
        - Medicament button opens wizard with medicament, dose, frequency fields
    """,
    'author': 'Custom',
    'depends': [
        'oehealth',
        'oehealth_inpatient',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/medical_inpatient_views.xml',
        'wizard/doctor_visit_medicament_wizard_view.xml',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
