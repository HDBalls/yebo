from datetime import datetime
import ast
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.addons.base.models import decimal_precision as dp
from odoo.exceptions import UserError
from odoo.tools import DEFAULT_SERVER_DATE_FORMAT as DF


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    payment_source = fields.Selection(
        [('Bank Payment', 'Bank Payment'), ('Electronic Payment', 'Electronic Payment')],
        string='Payment Source', default='Bank Payment', store=True)
    pssp_source = fields.Char(string='PSSP Source', store=True)
    pssp_channel = fields.Char(string='PSSP Channel', store=True)
    ins_partner_id = fields.Many2one('res.partner', string='Customer')
