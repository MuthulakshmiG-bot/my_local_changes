{
    'name': 'Employee Custom Fields',
    'version': '1.1',
    'summary': 'Employee Custom Fields',
    'website': 'https://www.odoo.com/app/invoicing',
    'depends': ['hr'],
    'data': [
        'data/sequence.xml',
        'views/hr_employee_views.xml',
        'views/res_partner_bank_views.xml'
    ],
    'installable': True,
    'application': True,
    'author': 'Minu',
    'license': 'LGPL-3',
}
