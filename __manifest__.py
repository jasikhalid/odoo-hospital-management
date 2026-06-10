{
    'name': 'Hospital Management',
    'application': True,
    'depends': ['base','mail','stock','hr'],
    'version': '1.0',
    'data':[
        'security/ir.model.access.csv',
        'data/seq.xml',
        'data/patient_automation.xml',
        'views/hospital_appointment_views.xml',
        'views/hospital_department_views.xml',
        'views/hospital_department_views.xml',
        'views/hospital_patient_views.xml',
        'views/hr_employee_views.xml',
        'views/hospital_menus_views.xml',

    ],
}