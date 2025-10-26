from odoo import _, api, models, fields
from odoo.exceptions import UserError


class MyCompany(models.Model):
    # _inherit = 'res.company'
    _name = 'my.company'
    _description = 'Insurance Management'

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)

