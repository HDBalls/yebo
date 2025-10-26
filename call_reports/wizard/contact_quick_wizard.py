import time
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError


class CustomerQuickView(models.TransientModel):
    _name = "contact.quick.wizard"
    _description = "Customer Quick View Wizard"

    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    claim_id = fields.Many2one('claim.details', string='Claim')
    partner_id = fields.Many2one(related='claim_id.partner_id', string='Customer')
    lga_id = fields.Many2one(related='claim_id.partner_id.lga_id', string='LGA')
    lga_id_id = fields.Integer(related='claim_id.partner_id.lga_id.id', string='LGA ID')
    comment = fields.Html(related='claim_id.partner_id.comment', string='Comments')
    product_id = fields.Many2one(related='claim_id.policy_type', string='Product')
    recency_factor_progress = fields.Selection(related='partner_id.recency_factor_progress')
    frequency_factor_progress = fields.Selection(related='partner_id.frequency_factor_progress')
    monetary_factor_progress = fields.Selection(related='partner_id.monetary_factor_progress')
    risk_factor_progress = fields.Selection(related='partner_id.risk_factor_progress')
    claims_factor_progress = fields.Selection(related='partner_id.claims_factor_progress')
    satisfaction_factor_progress = fields.Selection(related='partner_id.satisfaction_factor_progress')
    total_customer_factor = fields.Float(string='Customer Factor')
    company_id = fields.Many2one(related='partner_id.company_id', string='Company')
    insurance_count = fields.Integer(compute='compute_count_insurance')
    rejected_claim_count = fields.Integer(compute='compute_count_rejected_claim')
    claim_count = fields.Integer(compute='compute_count_claim')
    trigger = fields.Boolean()

    # PRODUCT
    num_sales = fields.Integer(compute='compute_num_sales')
    num_claims = fields.Integer(compute='compute_num_claims')
    num_claims_per = fields.Float(compute='compute_num_claims_per')
    num_frauds = fields.Integer(compute='compute_num_frauds')
    num_frauds_per = fields.Float(compute='compute_num_frauds_per')
    num_lost = fields.Integer(compute='compute_num_lost')
    num_lost_per = fields.Float(compute='compute_num_lost_per')
    num_stolen = fields.Integer(compute='compute_num_stolen')
    num_stolen_per = fields.Float(compute='compute_num_stolen_per')
    num_damaged = fields.Integer(compute='compute_num_damaged')
    num_damaged_per = fields.Float(compute='compute_num_damaged_per')

    # LOCATION
    numl_sales = fields.Integer(compute='compute_numl_sales')
    numl_claims = fields.Integer(compute='compute_numl_claims')
    numl_claims_per = fields.Float(compute='compute_numl_claims_per')
    numl_frauds = fields.Integer(compute='compute_numl_frauds')
    numl_frauds_per = fields.Float(compute='compute_numl_frauds_per')
    numl_lost = fields.Integer(compute='compute_numl_lost')
    numl_lost_per = fields.Float(compute='compute_numl_lost_per')
    numl_stolen = fields.Integer(compute='compute_numl_stolen')
    numl_stolen_per = fields.Float(compute='compute_numl_stolen_per')
    numl_damaged = fields.Integer(compute='compute_numl_damaged')
    numl_damaged_per = fields.Float(compute='compute_numl_damaged_per')

    @api.depends('trigger', 'claim_count')
    def compute_count_claim(self):
        for record in self:
            record.claim_count = self.env['claim.details'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id)])

    @api.depends('trigger', 'rejected_claim_count')
    def compute_count_rejected_claim(self):
        for record in self:
            record.rejected_claim_count = self.env['claim.details'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id), ('claim_rejected', '=', True)])

    @api.depends('trigger', 'insurance_count')
    def compute_count_insurance(self):
        for record in self:
            record.insurance_count = self.env['insurance.policy'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id), ('company_id', '=', self.company_id.id)])

    @api.depends('trigger', 'num_sales')
    def compute_num_sales(self):
        for record in self:
            record.num_sales = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_sales

    @api.depends('trigger', 'num_claims')
    def compute_num_claims(self):
        for record in self:
            record.num_claims = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_claims

    @api.depends('trigger', 'num_frauds')
    def compute_num_frauds(self):
        for record in self:
            record.num_frauds = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_frauds

    @api.depends('trigger', 'num_lost')
    def compute_num_lost(self):
        for record in self:
            record.num_lost = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_lost

    @api.depends('trigger', 'num_stolen')
    def compute_num_stolen(self):
        for record in self:
            record.num_stolen = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_stolen

    @api.depends('trigger', 'num_damaged')
    def compute_num_damaged(self):
        for record in self:
            record.num_damaged = self.env['product.template'].with_user(1).search(
                [('id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]).num_damaged

    @api.depends('trigger', 'num_claims_per', 'num_sales')
    def compute_num_claims_per(self):
        for record in self:
            if record.num_sales > 0:
                record.num_claims_per = record.num_claims / record.num_sales
            else:
                record.num_claims_per = 0

    @api.depends('trigger', 'num_frauds_per', 'num_claims', 'num_frauds')
    def compute_num_frauds_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_frauds_per = record.num_frauds / record.num_claims
            else:
                record.num_frauds_per = 0

    @api.depends('trigger', 'num_lost_per', 'num_claims')
    def compute_num_lost_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_lost_per = record.num_lost / record.num_claims
            else:
                record.num_lost_per = 0

    @api.depends('trigger', 'num_stolen_per', 'num_claims')
    def compute_num_stolen_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_stolen_per = record.num_stolen / record.num_claims
            else:
                record.num_stolen_per = 0

    @api.depends('trigger', 'num_damaged_per', 'num_claims')
    def compute_num_damaged_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_damaged_per = record.num_damaged / record.num_claims
            else:
                record.num_damaged_per = 0

    # LOCAL GOVERNMENT DATA
    @api.depends('trigger', 'numl_sales')
    def compute_numl_sales(self):
        for record in self:
            record.numl_sales = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_sales

    @api.depends('trigger', 'numl_claims')
    def compute_numl_claims(self):
        for record in self:
            record.numl_claims = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_claims

    @api.depends('trigger', 'numl_frauds')
    def compute_numl_frauds(self):
        for record in self:
            record.numl_frauds = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', int(self.lga_id.id)), ('company_id', '=', self.company_id.id)]).num_frauds

    @api.depends('trigger', 'numl_lost')
    def compute_numl_lost(self):
        for record in self:
            record.numl_lost = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_lost

    @api.depends('trigger', 'numl_stolen')
    def compute_numl_stolen(self):
        for record in self:
            record.numl_stolen = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_stolen

    @api.depends('trigger', 'numl_damaged')
    def compute_numl_damaged(self):
        for record in self:
            record.numl_damaged = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_damaged

    @api.depends('trigger', 'numl_claims_per', 'numl_sales')
    def compute_numl_claims_per(self):
        for record in self:
            if record.numl_sales > 0:
                record.numl_claims_per = record.numl_claims / record.numl_sales
            else:
                record.numl_claims_per = 0

    @api.depends('trigger', 'numl_frauds_per', 'numl_claims', 'numl_frauds')
    def compute_numl_frauds_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_frauds_per = record.numl_frauds / record.numl_claims
            else:
                record.numl_frauds_per = 0

    @api.depends('trigger', 'numl_lost_per', 'numl_claims')
    def compute_numl_lost_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_lost_per = record.numl_lost / record.numl_claims
            else:
                record.numl_lost_per = 0

    @api.depends('trigger', 'numl_stolen_per', 'numl_claims')
    def compute_numl_stolen_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_stolen_per = record.numl_stolen / record.numl_claims
            else:
                record.numl_stolen_per = 0

    @api.depends('trigger', 'numl_damaged_per', 'numl_claims')
    def compute_numl_damaged_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_damaged_per = record.numl_damaged / record.numl_claims
            else:
                record.numl_damaged_per = 0
