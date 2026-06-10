from odoo import fields,models

class HospitalDepartment(models.Model):
    _name = 'hospital.department'


    name = fields.Char(string="Department")
    doctor_ids = fields.Many2many("hr.employee",string="Doctor")