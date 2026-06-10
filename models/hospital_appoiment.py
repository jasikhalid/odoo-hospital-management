from docutils.nodes import warning
from odoo import fields,models,api
from datetime import datetime
from odoo.exceptions import UserError

class HospitalAppointment(models.Model):
    _name = 'hospital.appointment'
    _description = 'Hospital appointment'

    _sql_constraints = [('order_product_uniq', 'unique (prescription_ids.product_id)',
                         'Duplicate products in order line not allowed !')]

    name=fields.Char(string="Name",default=lambda self: 'New')
    patient_id = fields.Many2one('hospital.patient',string="Patient")
    hs_department_id = fields.Many2one('hospital.department', string="Department")
    doctor_id = fields.Many2one('hr.employee',string="Doctor")
    appointment_datetime= fields.Datetime()
    consultation_fee = fields.Float(string="Consultation Fee")
    symptoms = fields.Html(string="Symptoms")
    diagnosis = fields.Html(string="Diagnosis")
    prescription_ids = fields.One2many('hospital.prescription.line','appointment_id',string="Prescription")
    state = fields.Selection(string="State", selection=[('draft', 'Draft'), ('scheduled', 'Scheduled'), ('consultation', 'Consultation'),('completed', 'Completed'),('cancelled', 'Cancelled')],default='draft')
    medicine_total = fields.Float(string="Medicine Total",compute='_compute_med_total',store=True)
    doc_ids=fields.Many2many('hr.employee',compute='get_employees')
    total = fields.Float(string='Total',compute='_compute_total',store=True)

    @api.model
    def create(self, vals_list):
        """Sequence"""
        for vals in vals_list:
            if vals.get('name','New')== 'New':
                vals['name'] = (self.env['ir.sequence'].next_by_code('hospital.appointment'))
            return super().create(vals_list)

    @api.onchange('hs_department_id')
    def get_employees(self):
        for rec in self:
            if rec.hs_department_id:
                rec.doc_ids = rec.hs_department_id.doctor_ids
            else:
                rec.doc_ids=False

    @api.onchange('appointment_datetime')
    def check_appointment_date(self):
        now = datetime.today()
        if self.appointment_datetime:
            if self.appointment_datetime < now:
                raise UserError ("The appointment date is past")
                return False

    @api.constrains('patient_id','appointment_datetime')
    def prevent_appointment(self):
        records=self.env['hospital.appointment'].search([])
        for rec in records:
            if rec.patient_id == self.patient_id and rec.appointment_datetime == self.appointment_datetime and rec.id != self.id:
                raise UserError("Already appointed")

    @api.constrains('doctor_id', 'appointment_datetime')
    def prevent_appointment(self):
        records = self.env['hospital.appointment'].search([])
        for rec in records:
            if rec.doctor_id == self.doctor_id and rec.appointment_datetime == self.appointment_datetime and rec.id != self.id:
                raise UserError("Doctor is Busy")

    @api.depends('state')
    def action_schedule(self):
        if self.patient_id and self.doctor_id:
            self.write({'state': 'scheduled'})
        else:
            if not self.patient_id:
                raise UserError('No Patient mentioned')
            if not self.doctor_id:
                raise UserError('No Doctor assigned')
    def action_consultation(self):
        self.write({'state': 'consultation'})
    def action_completed(self):
        if not self.diagnosis:
            raise UserError('Diagnosis Required')
        if not self.prescription_ids:
            raise UserError('Atleast one prescription line required')
        else:
            self.write({'state': 'completed'})
    def action_cancel(self):
        self.write({'state': 'cancelled'})
    def action_draft(self):
        self.write({'state':'draft'})

    @api.depends('prescription_ids.subtotal')
    def _compute_med_total(self):
        for rec in self:
            total=sum(rec.prescription_ids.mapped('subtotal'))
            rec.medicine_total=total

    @api.depends('consultation_fee','medicine_total')
    def _compute_total(self):
        for rec in self:
            rec.write({'total':rec.consultation_fee+rec.medicine_total})

    @api.constrains('prescription_ids')
    def checks_dublicate_medcine(self):
        k=self.env['hospital.prescription.line'].search([('appointment_id','=',self.ids)])
        list=[]
        for rec in k:
            list.append(rec.product_id)
        for i in list:
            if list.count(i) > 1:
                raise UserError("Same medicines in prescription")

    def unlink(self):
        for rec in self:
            if rec.state == 'completed':
                raise UserError(
                    "You cannot delete a completed appointments."
                )
        return super().unlink()




