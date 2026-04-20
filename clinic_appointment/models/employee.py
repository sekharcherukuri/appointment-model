from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ClinicEmployee(models.Model):
    _name = 'clinic.employee'
    _description = 'Clinic Employee'

    name = fields.Char(string="Name", required=True)
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string="Gender", required=True)
    phone = fields.Char(string="Phone Number")
    email = fields.Char(string="Email")
    user_id = fields.Many2one('res.users', string="Linked User", ondelete='set null')
    available_from = fields.Float(string="Available From")  # widget in form handles time
    available_to = fields.Float(string="Available To")
    active = fields.Boolean(string="Active", default=True)

    role = fields.Selection([
        ('doctor', 'Doctor'),
        ('receptionist', 'Receptionist'),
        ('nurse', 'Nurse'),
        ('lab', 'Lab Technician')
    ], string="Role", required=True)

    @api.constrains('available_from', 'available_to')
    def _check_time(self):
        for rec in self:
            if rec.available_from >= rec.available_to:
                raise ValidationError("Available From time must be less than Available To time.")
