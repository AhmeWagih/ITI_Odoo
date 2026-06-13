{
    'name': 'HMS',
    'version': '1.1',
    'summary': 'Hospitals Management System',
    'description': 'A module for managing hospital patients, departments, and doctors.',
    'category': 'Healthcare',
    'author': 'Wagih',
    'depends': ['base'],
    'data': [
        'views/hms_patient.xml',
        'views/hms_department.xml',
        'views/hms_doctor.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
