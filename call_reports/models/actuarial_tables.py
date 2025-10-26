from odoo import _, api, models, fields, SUPERUSER_ID
import datetime
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta


class LifeActuarial(models.Model):
    _name = 'life.actuarial'
    _description = 'Life Actuarial'
    _order = 'company_id,exact_age'

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    company_id = fields.Many2one('res.company', 'Company')
    exact_age = fields.Integer(string='Exact Age', store=True)
    death_probability_m = fields.Float(string='Death Probability (Male)', digits=(16, 8))
    no_of_lives_m = fields.Integer(string='No of Lives (Male)')
    life_expectancy_m = fields.Float(string='Life Expectancy (Male)')
    death_probability_f = fields.Float(string='Death Probability (Female)', digits=(16, 8))
    no_of_lives_f = fields.Integer(string='No of Lives (Female)')
    life_expectancy_f = fields.Float(string='Life Expectancy (Female)')

class ModelData(models.Model):
    _name = 'actuarial.data.table'
    _description = 'Model Data'

    company_id = fields.Many2one('res.company', string='Company', store=True)
    num_sales = fields.Integer('Number of Sales', store=True)
    num_claims = fields.Integer('Number of Claims', store=True, default=0)
    num_frauds = fields.Integer('Fraud Attempts', store=True, default=0)
    num_lost = fields.Integer(' - Lost', store=True, default=0)
    num_stolen = fields.Integer(' - Stolen', store=True, default=0)
    num_damaged = fields.Integer(' - Damaged', store=True, default=0)
    lga_code = fields.Many2one('res.country.state.lga', store=True, string='LGA')
    lga_name = fields.Char('LGA Name')
    # product_id = fields.Many2one('product.product', string='Product', store=True) BALANTA
    product_id = fields.Many2one('product.template', string='Product', store=True)
    type = fields.Selection([('claim', 'claim'), ('sale', 'sale'), ('fraud', 'fraud')], string='Data Type')
    sub_type = fields.Selection([('accident', 'Accident'), ('theft', 'Theft'), ('damage', 'Damage'), ('lost', 'Lost/Misplaced')], string='Data Sub Type')
    sub_type_char = fields.Char(string='Data Sub Type')
    product_type_char = fields.Char(string='Product Type')
    record_id = fields.Integer(string='Record Id')
    processes = fields.Boolean(string='Processed')





