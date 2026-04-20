{
    'name': 'Clinic Appointment System',
    'version': '1.1',
    'category': 'Healthcare',
    'summary': 'Doctor appointment booking with specialization filtering and automated follow-ups',
    'author': 'TSSS',
    'depends': ['base', 'mail', 'website', 'web'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
       

        'data/sequence.xml',
        'data/cron.xml',
        'data/mail_templates.xml',
        'data/specializations.xml',
        'data/disease.xml',
        'data/department.xml',
        'data/lab_test_name.xml',

        'reports/appointment_template.xml',
        'reports/appointment_report.xml',
        
        
        'views/employee_views.xml',
        'views/appointment_views.xml',
        'views/diagnosis_views.xml',
        'views/enquiry_views.xml',
        'views/medicine_views.xml',
        'views/prescription.xml',
        'views/appointment_report.xml',
        'views/clinic_patient_monitoring_views.xml',
        'views/hospital_room_booking_views.xml',
        'views/clinic_lab_test_views.xml',


        'views/lab_request_views.xml',
        'views/lab_test_line_views.xml',

        'views/graph_views.xml',
        'views/patient_views.xml',

        'views/lab_menu.xml',
        'views/menu.xml',
        'views/dashboard_template.xml',
        'views/chatbot_session_views.xml',
        'views/chatbot_menu.xml',

        'views/website_templates.xml',
    ],
    'images': [
        'static/description/Hero banner.png',
        'static/description/About page.png',
        'static/description/ActiveLife Multispeciality Clinic.png',
        'static/description/female_doctor.png',
        'static/description/male_doctor.png',
        'static/description/male_nurse.png',
        'static/description/female_nurse.png',
        'static/description/male_lab_technician.png',
        'static/description/female_lab_technician.png',
        'static/description/female_receptionist.png',
        'static/description/male_receptionist.png',
    ],
    'installable': True,
    'application': True,
}