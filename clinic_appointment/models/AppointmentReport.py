from odoo import models, fields, api
import io
import base64
from openpyxl import Workbook

class ClinicAppointmentReport(models.TransientModel):
    _name = 'clinic.appointment.report'
    _description = 'Appointment Report'

    report_type = fields.Selection([
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
    ], required=True)

    doctor_id = fields.Many2one(
        'clinic.employee',
        string="Doctor",
        domain=[('role', '=', 'doctor')]
    )

    date_from = fields.Date(string="From Date")
    date_to = fields.Date(string="To Date")

    

    def action_generate_report(self):

        domain = [
            ('appointment_date', '>=', self.date_from),
            ('appointment_date', '<=', self.date_to)
        ]

        if self.doctor_id:
            domain.append(('doctor_id', '=', self.doctor_id.id))

        records = self.env['clinic.appointment'].search(domain)

        total = len(records)
        confirmed = len(records.filtered(lambda r: r.state == 'confirmed'))
        done = len(records.filtered(lambda r: r.state == 'done'))
        cancelled = len(records.filtered(lambda r: r.state == 'cancelled'))

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Report Generated',
                'message': f"Total: {total}, Done: {done}, Confirmed: {confirmed}, Cancelled: {cancelled}",
                'type': 'success',
            }
        }
    
    @api.onchange('report_type')
    def _onchange_report_type(self):
        today = fields.Date.today()

        if self.report_type == 'monthly':
            self.date_from = today.replace(day=1)
            self.date_to = today

        elif self.report_type == 'quarterly':
            month = ((today.month - 1) // 3) * 3 + 1
            self.date_from = today.replace(month=month, day=1)
            self.date_to = today

        elif self.report_type == 'yearly':
            self.date_from = today.replace(month=1, day=1)
            self.date_to = today

    def action_download_excel(self):
        domain = [
            ('appointment_date', '>=', self.date_from),
            ('appointment_date', '<=', self.date_to)
        ]

        records = self.env['clinic.appointment'].search(domain)

        wb = Workbook()
        ws = wb.active
        ws.title = "Appointments"

        # Header
        ws.append([
            'Appointment ID', 'Patient', 'Doctor',
            'Date', 'State', 'Phone'
        ])

        # Data
        for rec in records:
            ws.append([
                rec.appointment_id,
                rec.patient_name,
                rec.doctor_id.name,
                str(rec.appointment_date),
                rec.state,
                rec.phone
            ])

        file_stream = io.BytesIO()
        wb.save(file_stream)
        file_stream.seek(0)

        file_data = base64.b64encode(file_stream.read())

        attachment = self.env['ir.attachment'].create({
            'name': 'Appointment Report.xlsx',
            'type': 'binary',
            'datas': file_data,
            'res_model': self._name,
            'res_id': self.id,
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }
    
    def action_print_pdf(self):
        domain = [
            ('appointment_date', '>=', self.date_from),
            ('appointment_date', '<=', self.date_to)
        ]

        if self.doctor_id:
            domain.append(('doctor_id', '=', self.doctor_id.id))



        # ✅ FETCH REAL APPOINTMENTS

        appointments = self.env['clinic.appointment'].search(domain)



        # 🔥 IMPORTANT: pass appointments (NOT self)

        return self.env.ref(

        'clinic_appointment.report_appointment_pdf'

        ).with_context(
            date_from=self.date_from,
            date_to=self.date_to
        ).report_action(appointments)
    
    def action_view_analysis(self):
        domain = [
            ('appointment_date', '>=', self.date_from),
            ('appointment_date', '<=', self.date_to)
        ]

        if self.doctor_id:
            domain.append(('doctor_id', '=', self.doctor_id.id))

        # Grouping logic
        if self.report_type == 'monthly':
            group_by = 'appointment_date:month'
        elif self.report_type == 'quarterly':
            group_by = 'appointment_date:quarter'
        else:
            group_by = 'appointment_date:year'

        return {
            'type': 'ir.actions.act_window',
            'name': 'Appointment Analysis',
            'res_model': 'clinic.appointment',
            'view_mode': 'list,graph,pivot',
            'domain': domain,
            'context': {
                'group_by': ['doctor_id', group_by]
            },
        }