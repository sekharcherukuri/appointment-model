from odoo import models, fields

class ClinicDashboardGraph(models.Model):
    _name = 'clinic.dashboard.graph'
    _description = 'Dashboard Graph Data'

    dashboard_id = fields.Many2one('clinic.dashboard')
    month = fields.Char(string="Month")
    count = fields.Integer(string="Appointments")

    def action_open_graph(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Appointment Trends',
            'res_model': 'clinic.dashboard.graph',
            'view_mode': 'graph',
            'target': 'current',
        }