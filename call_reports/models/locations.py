from odoo import _, api, models, fields, SUPERUSER_ID
import datetime
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta


class LocalGovernment(models.Model):
    _name = 'res.country.state.lga'
    _description = 'Local Governments'

    state_id = fields.Many2one('res.country.state', store=True, string='State')
    country_id = fields.Many2one('res.country', store=True,
                               string='Country')
    lga_code = fields.Char('LGA Code', store=True)
    name = fields.Char('LGA Name', store=True)
    company_id = fields.Many2one('res.company', string='Company', store=True)
    num_sales = fields.Integer('Number of Sales', store=True)
    num_claims = fields.Integer('Number of Claims', store=True)
    num_frauds = fields.Integer('Fraud Attempts', store=True)
    num_lost = fields.Integer(' - Lost', store=True)
    num_stolen = fields.Integer(' - Stolen', store=True)
    num_damaged = fields.Integer(' - Damaged', store=True)

    learning_location_weight_sales = fields.Float('Sales Weighting', default=0.3)
    learning_location_weight_fraud = fields.Float('Fraud Weighting', default=0.3)
    learning_location_weight_claims = fields.Float('Claims Weighting', default=0.4)
    learning_location_weight_claims_lost = fields.Float(' - Lost', default=0.4)
    learning_location_weight_claims_stolen = fields.Float(' - Stolen', default=0.3)
    learning_location_weight_claims_damaged = fields.Float(' - Damaged', default=0.3)

    def action_get_default_loc_weights(self):
        self.write({
            'learning_location_weight_sales': self.company_id.learning_location_weight_sales,
            'learning_location_weight_fraud': self.company_id.learning_location_weight_fraud,
            'learning_location_weight_claims': self.company_id.learning_location_weight_claims,
            'learning_location_weight_claims_lost': self.company_id.learning_location_weight_claims_lost,
            'learning_location_weight_claims_stolen': self.company_id.learning_location_weight_claims_stolen,
            'learning_location_weight_claims_damaged': self.company_id.learning_location_weight_claims_damaged
        })



