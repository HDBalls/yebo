# -*- coding: utf-8 -*-
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from odoo import api, fields, models


class search(models.Model):
    _inherit = 'res.partner'

    non_employee = fields.Boolean('Non Employee', default=True, store=True)
    demo_employee = fields.Boolean()
    lga_id = fields.Many2one('res.country.state.lga', 'lga_code', store=True, domain="[('state_id', '=', state_id)]")
    property_account_expense_id = fields.Many2one('account.account', string='Account Expenses')
    country_default_id = fields.Many2one('res.country', string='Default Country')
    ins_employee_id = fields.Many2one('hr.employee', string='Salesperson', help='The internal user in charge of this contact.')
    c_relationship = fields.Many2one('lov.others.type', string='Relationship', required=False,
                                     domain="[('lov_type', '=', 'dependant_relationship')]")
    c_relationship_name = fields.Char(related='c_relationship.name')
    date_of_birth = fields.Date(string='Date of Birth')
    birthday = fields.Boolean(string='Customers Birthday')
    age = fields.Integer(compute='update_age_one', string='Age', store=True)
    relationship_gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    dependant = fields.Boolean(string='Dependant', default=False)
    prospect = fields.Boolean(string='Prospect', default=False)
    customerId = fields.Char(string='External API Id')
    customer_source = fields.Selection([('yeboai', 'Yebo AI'), ('internal', 'Internal')], string='Source', default='internal')
    demo_customer = fields.Boolean(string='Demo Customer', default=False)
    generate_leads_from_quotations = fields.Boolean(related='company_id.generate_leads_from_quotations', store=True)
    partner_assets_line = fields.One2many('customer.assets', 'partner_id', string="Assets")
    fraud_reports_line = fields.One2many('customer.fraud', 'partner_id', string="Frauds")
    member_ids = fields.One2many('res.partner', 'parent_id', string='Contact', domain=[('active', '=', True), ('c_relationship_name', '=', 'Member')])
    dependant_ids = fields.One2many('res.partner', 'parent_id', string='Contact', domain=[('active', '=', True), ('c_relationship_name', '=', 'Dependant')])
    len_member_ids = fields.Integer(string='Members', compute='_len_member_ids')
    len_dependant_ids = fields.Integer(string='Dependants', compute='_len_dependant_ids')
    assured_amount = fields.Monetary()
    riders = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'riders')]",
                             string='Riders')

    @api.depends('date_of_birth')
    def update_age_one(self):
        for rec in self:
            birthday = False
            today = datetime.date.today()
            birth_date = rec.date_of_birth
            if birth_date:
                start_date = datetime.strptime(str(today), "%Y-%m-%d")
                end_date = datetime.strptime(str(birth_date), "%Y-%m-%d")

                delta = datetime.relativedelta(end_date, start_date)

                if delta.months == 0 and delta.days == 0:
                    birthday = True
                rec.write({
                    'age': abs(int(delta.years)),
                    'birthday': birthday
                })

    @api.depends('member_ids')
    def _len_member_ids(self):
        for rec in self:
            rec.len_member_ids = len(rec.member_ids)

    @api.depends('dependant_ids')
    def _len_dependant_ids(self):
        for rec in self:
            rec.len_dependant_ids = len(rec.dependant_ids)

    @api.depends('partner_assets_line')
    def _compute_count_assets(self):
        for rec in self:
            rec.count_assets = len(rec.partner_assets_line)

    count_assets = fields.Integer(compute='_compute_count_assets', string="No of Assets")

    def get_insurance(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Policies',
            'view_mode': 'tree,form',
            'res_model': 'insurance.policy',
            'domain': [('partner_id', '=', self.id)],
            'context': "{'create': False}"
        }

    def compute_count_insurance(self):
        for record in self:
            record.insurance_count = self.env['insurance.policy'].search_count(
                [('partner_id', '=', self.id)])

    insurance_count = fields.Integer(compute='compute_count_insurance')

    def compute_count_active_insurance(self):
        for record in self:
            record.active_insurance_count = self.env['insurance.policy'].search_count(
                [('partner_id', '=', self.id), ('state', '!=', 'closed')])

    active_insurance_count = fields.Integer(compute='compute_count_active_insurance')

    def get_quotations(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sales',
            'view_mode': 'tree,form',
            'res_model': 'sale.order',
            'domain': ['&', ('partner_id', '=', self.id), ('state', 'in', ['draft', 'sent'])],
            'context': "{'create': False}"
        }

    def compute_count_quotations(self):
        for record in self:
            record.quotations_count = self.env['sale.order'].search_count([('partner_id', '=', self.id), ('state', 'in', ['draft', 'sent'])])

    quotations_count = fields.Integer(compute='compute_count_quotations')

    def get_sales(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Sales',
            'view_mode': 'tree,form',
            'res_model': 'sale.order',
            'domain': ['&', ('partner_id', '=', self.id), ('state', '=', 'sale')],
            'context': "{'create': False}"
        }

    def compute_count_sales(self):
        for record in self:
            record.sales_count = self.env['sale.order'].search_count([('partner_id', '=', self.id), ('state', '=', 'sale')])

    sales_count = fields.Integer(compute='compute_count_sales')

    def get_claims(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Claims',
            'view_mode': 'tree,form',
            'res_model': 'claim.details',
            'domain': [('partner_id', '=', self.id)],
            'context': "{'create': False}"
        }

    def compute_count_claim(self):
        for record in self:
            record.claim_count = self.env['claim.details'].search_count(
                [('partner_id', '=', self.id), ('soft_delete', '=', False)])

    claim_count = fields.Integer(compute='compute_count_claim')

    def compute_count_rejected_claim(self):
        for record in self:
            record.rejected_claim_count = self.env['claim.details'].search_count(
                [('partner_id', '=', self.id), ('claim_rejected', '=', True)])

    rejected_claim_count = fields.Integer(compute='compute_count_rejected_claim')

    # def create_quotation(self):
    #     self.ensure_one()
    #     return {
    #         'type': 'ir.actions.act_window',
    #         'name': 'Quotation',
    #         'view_mode': 'form',
    #         'res_model': 'sale.order',
    #         'domain': [('partner_id', '=', self.id)],
    #         'context': "{'default_partner_id': active_id}",
    #         # 'context': "{'create': True}",
    #         #
    #
    #     }

    def create_quotation(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Quotation',
            'view_mode': 'form',
            'target': 'new',
            'res_model': 'contact.quick.quotation.wizard',
            'domain': [('partner_id', '=', self.id)],
            'context': "{'default_partner_id': active_id}",
        }

    def create_lead(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Leads',
            'view_mode': 'form',
            'res_model': 'crm.lead',
            'domain': [('partner_id', '=', self.id)],
            'context': "{'default_partner_id': active_id}",
            # 'context': "{'create': True}",
            #

        }

    def _payment_total(self):
        for record in self:
            record.total_paid = sum(self.env['account.payment'].search(
                [('partner_id', '=', self.id)]).mapped('amount'))

    total_paid = fields.Monetary(compute='_payment_total', string="Payments")

    def get_payment(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Payments',
            'view_mode': 'tree,form',
            'res_model': 'account.payment',
            'domain': [('partner_id', '=', self.id)],
            'context': "{'create': False}"
        }

    def _ticket_count(self):
        for record in self:
            record.ticket_count = self.env['help.ticket'].search_count(
                [('customer_id', '=', self.id)])

    ticket_count = fields.Integer(compute='_ticket_count', string="Tickets")

    def get_ticket(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Tickets',
            'view_mode': 'tree,form',
            'res_model': 'help.ticket',
            'domain': [('customer_id', '=', self.id)],
            'context': "{'create': True}"
        }

    def get_ticket_none(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Tickets',
            'view_mode': 'form',
            'res_model': 'help.ticket',
            'domain': [('customer_id', '=', self.id)],
            'context': "{'default_customer_id': active_id}"
        }





