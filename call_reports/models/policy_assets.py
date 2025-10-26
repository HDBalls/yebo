from odoo import _, api, models, fields, SUPERUSER_ID
import datetime
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta


class PolicyAssets(models.Model):
    _name = 'policy.assets'
    _description = 'Policy Assets'

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    invoice_id = fields.Many2one('account.move', string='Invoices and Endorsements', store=True)
    partner_id = fields.Many2one('res.partner', string='Customer', store=True)
    policy_id = fields.Many2one('insurance.policy', string='Policies', store=True)
    endorsement_comments = fields.Html('Endorsement Notes', store=True)
    policy_clauses_comments = fields.Html('Clauses', store=True)
    policy_expiration = fields.Datetime(string='Expiration', store=True)

    # VEHICLES
    vehicle_brand = fields.Many2one('car.vehicle.model.brand', string='Brand_id')
    vehicle_brand_name = fields.Char(related='vehicle_brand.name', string='Brand')
    vehicle_model = fields.Many2one('car.vehicle.model', string='Model Id')
    vehicle_model_name = fields.Char(related='vehicle_model.name', string='MOdel')
    vehicle_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_type')]", string='Vehicle Type')
    vehicle_usage = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_usage')]", string='Vehicle Usage', store=True)
    license_plate = fields.Char('License Plate', help='Vehicle license plate')
    vin_sn = fields.Char('Chassis Number', store=True)
    manufacture_year = fields.Char(string='Year of Manufacture')



