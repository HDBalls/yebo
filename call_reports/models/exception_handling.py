from odoo import models, fields
from odoo.exceptions import UserError

class Exceptions(models.Model):
    _name = 'exception.handling'
    _description = "Exceptions"

    model = fields.Char('Model')
    employee_name = fields.Char('Employee Name')
    record_name = fields.Char('Record Name')
    error_message = fields.Text('Error Message')


