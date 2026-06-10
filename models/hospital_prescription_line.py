from odoo import fields,models,api
from odoo.exceptions import UserError


class Hospital(models.Model):
    _name = 'hospital.prescription.line'
    _description = 'Hospital prescription line'

    appointment_id=fields.Many2one('hospital.appointment',string="Appointment")
    product_id = fields.Many2one('product.product',string="Product")
    days = fields.Integer(string="Days")
    dosage = fields.Char(string="Dose")
    quantity = fields.Float(string="Quantity")
    unit_price = fields.Float(string="Unit price")
    subtotal = fields.Integer(compute='_compute_subtotal_consumed', string='Subtotal')

    @api.onchange('unit_price', 'quantity')
    def _compute_subtotal_consumed(self):
        for record in self:
            record.subtotal = record.unit_price * record.quantity

    @api.onchange('product_id')
    def unit_price_change(self):
        self.unit_price = self.product_id.lst_price

    @api.constrains('quantity')
    def quantity_check(self):
        for rec in self:
            if rec.quantity == 0:
                raise UserError('There is zero quantity in a product')

    # @api.constrains('appointment_id')
    # def dublicate_med(self):
    #     k=self.env['hospital.prescription.line'].search([('appointment_id','=',self.appointment_id)])



