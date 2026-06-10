from odoo import fields,models

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    is_doctor = fields.Boolean(string='Is Doctor')
    specialization = fields.Char(string='Specialization')
    is_available = fields.Boolean(string='Is Available')