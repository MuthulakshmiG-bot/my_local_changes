{
    'name': 'Employee Documents',
    'version': '19.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Manage employee documents with expiry notifications',
    'author': 'krishnaraj',
    'depends': ['hr','mail', 'base_setup'],
    'data': [
        'security/ir.model.access.csv',
        'data/mail_template.xml',
        'data/scheduled_action.xml',
        'views/hr_employee_payroll_views.xml',
        'views/res_company_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
