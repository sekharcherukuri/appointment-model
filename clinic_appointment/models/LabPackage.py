
from odoo import models, fields, api

class LabPackage(models.Model):
    _name = 'clinic.lab.package'
    _description = 'Lab Package'

    name = fields.Char(required=True)
    code = fields.Char()
    price = fields.Float()

    test_ids = fields.Many2many('clinic.lab.test', string="Included Tests")

    description = fields.Text(string="Description")

    active = fields.Boolean(default=True)