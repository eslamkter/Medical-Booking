{
    'name': 'Medical Center Booking',
    'version': '19.0.1.1.0',
    'category': 'Healthcare',
    'summary': 'Patient Booking, Clinic Management & Revenue Tracking',
    'description': """
Medical Center Booking Module for Odoo 19 Community
=====================================================
- Patient registration with visit history & auto Patient ID
- Clinic configuration with booking prices per clinic
- Doctor management linked to clinics
- Appointment booking with automatic daily queue numbering per clinic
- Post-visit additional services (e.g. tooth extraction, filling)
- Payment tracking: Visit fee + additional services
- Printable receipt PDF (booking ref, queue #, clinic, amount paid)
- Live Dashboard: today's KPIs, per-clinic stats, live queue
- Finance: pivot & graph analysis with date-range report wizard
- Full configuration page for clinics, doctors, services & prices
    """,
    'author': 'Softobia',
    'website': 'https://softobia.com',
    'depends': ['base', 'mail', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence_data.xml',
        'data/medical_data.xml',
        'views/appointment_views.xml',
        'views/clinic_views.xml',
        'views/service_views.xml',
        'views/patient_views.xml',
        'views/finance_views.xml',
        'views/dashboard_views.xml',
        'views/menu_views.xml',
        'wizard/finance_report_wizard.xml',
        'report/appointment_receipt_template.xml',
        'report/appointment_receipt_report.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'medical_booking/static/src/css/medical_booking.css',
            'medical_booking/static/src/xml/dashboard.xml',
            'medical_booking/static/src/js/dashboard.js',
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
