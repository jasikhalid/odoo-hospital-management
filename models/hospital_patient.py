from odoo import fields,models,api
from datetime import date


class HospitalPatient(models.Model):
    _name = 'hospital.patient'
    _description = 'Hospital Patient'

    name=fields.Char(string="Name")
    dob = fields.Date(string="Date of Birth")
    age = fields.Integer(string="Age",store=True,compute="_compute_age")
    gender=fields.Selection(string="Gender", selection=[('male','Male'),('female','Female')])
    blood_group=fields.Selection(string="Blood Group", selection=[('o+','O+'),('o-','O-'),('a+','A+'),('a-','A-'),('b+','B+'),('b-','B-'),('ab+','AB+'),('ab-','AB-')])
    mobile = fields.Char(string="Mobile")
    department_id = fields.Many2one('hospital.department',string="Department")
    appointment_ids = fields.One2many('hospital.appointment','patient_id',string="Appointments")
    state = fields.Selection(string="State", selection=[('draft', 'Draft'), ('active', 'Active'), ('discharged', 'Discharged')],default='draft')
    appointment_count = fields.Integer(String='Appointment Count',compute="_compute_appointment_count",store=True)
    treatment_progress = fields.Float(string='Treatment progress',compute='_compute_progress')


    @api.depends('appointment_ids')
    def _compute_appointment_count(self):
        count = self.env['hospital.appointment'].search_count([('patient_id','=',self.id)])
        self.appointment_count = count

    @api.depends('dob')
    def _compute_age(self):
        today = date.today()
        if self.dob:
            self.age = today.year - self.dob.year - ((today.month, today.day) < (self.dob.month, self.dob.day))

    @api.depends('appointment_ids')
    def _compute_progress(self):
        for rec in self:
            completed_count = self.env['hospital.appointment'].search_count([('patient_id','=',rec.id),('state','=','completed')])
            count = self.env['hospital.appointment'].search_count(
                [('patient_id', '=', rec.id)])
        
            if count != 0:
                rec.treatment_progress = (completed_count/count)*100
            else:
                rec.treatment_progress = False


    def _change_state(self):
        to_process = self.search([])
        for rec in to_process:
            appointments = self.env['hospital.appointment'].search_count(
                [('patient_id', '=', rec.id), ('state', '=', 'completed')])
            if rec.appointment_count == appointments:
                rec.write({'state': 'discharged'})
            else:
                pass


        






