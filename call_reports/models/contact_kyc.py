# -*- coding: utf-8 -*-
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
from odoo import api, fields, models
from odoo.exceptions import UserError

class search(models.Model):
    _inherit = 'res.partner'

    recency_factor = fields.Float(string='Recency Value', default=10.0, store=True)
    recency_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='10', help='This derived by using the last time the customer bought insurance and is calculated with an expectation that a customer will buy insurance once every 36.4 days')
    frequency_factor = fields.Float(string='Frequency Value', default=10.0)
    frequency_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='5', help='This is calculated against the base company frequency factor threshold and is a company-wide parameter.')
    monetary_factor = fields.Float(string='Monetary Value', default=10.0)
    monetary_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='5', help='This is calculated based on the scale of performance against the individual customers in the system')
    risk_factor = fields.Float(string='Risk Value', default=10.0)
    risk_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='10', help='This is calculated based on the number of claims made by the customer and is looks at both the number of claims as well as the total amount of claims. It utilizes the company-wide claims threshold set and compares over a 365 day period.')
    wallet_share_factor = fields.Float(string='Wallet Share Value', default=10.0)
    wallet_share_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='0', help='This compares the number of assets that have been insured by the customer in the past versus those whose policies have elapsed. This is only for fixed, validated assets eg: vehicle, building.')
    claims_factor = fields.Float(string='Claims Value', default=10.0)
    claims_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='5', help='This is calculated based on the number of claims made by the customer and is looks at both the number of claims as well as the total amount of claims. It utilizes the company-wide claims threshold set and compares over a 365 day period.')
    satisfaction_factor = fields.Float(string='Satisfaction Value', default=10.0)
    satisfaction_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='10', help='This is based on the number of complaints that have been raised in the system versus non-complaints.')
    total_customer_factor = fields.Float(string='Customer Factor')
    total_customer_factor_progress = fields.Selection(
        [('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5'), ('6', '6'), ('7', '7'), ('8', '8'),
         ('9', '9'), ('10', '10')], default='10',
        help='This is based on the average of all the RFMCSR values.')
    bvn = fields.Char('BVN')
    nin = fields.Char('NIN')
    drivers_license = fields.Char('Drivers License')
    passport = fields.Char('Passport')
    tax_id = fields.Char('Tax Identifier')
    member_street = fields.Char('Member Street')
    member_street2 = fields.Char('Member Street 2')
    nationality = fields.Many2one('nationality.names', string='Nationality', store=True, default=lambda self: self.env['nationality.names'].search([('name', '=', 'Nigerian')]))
    attachment_ids = fields.Many2many('ir.attachment', 'id', 'attachment_id', string="Add Attachments", help="Any attachments related to the asset.")
    banks = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'bank_name')]", string='Bank')
    banks2 = fields.Many2one('res.bank', string='Bank')
    customer_occupation = fields.Many2one('occupation.names', string='Occupation')
    kyc_done = fields.Boolean('KYC Done?')
    not_exposed = fields.Boolean('Not Exposed')
    account_number = fields.Char('Account Number')
    account_type = fields.Selection([('Current', 'Current'), ('Savings', 'Savings')], string='Account Type')
    bank_branch = fields.Char('Bank Branch')
    # id_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'id_type')]", string='Identification')
    id_type = fields.Selection([('Passport', 'Passport'), ('NationalIDCard', 'National ID Card'), ('DriversLicence', 'Drivers Licence')], string='Identification', default='NationalIDCard')
    id_issue_date = fields.Date('ID Issue Date')
    id_issuing_authority = fields.Char('Issuing Authority')

    id_expiry_date = fields.Date('ID Expiry Date')
    income_source = fields.Text('Source(s) of Income')
    id_issuing_country = fields.Many2one('issuingcountry.names', string='Issuing Country', default=lambda self: self.env['issuingcountry.names'].search([('name', '=', 'Nigeria')]))
    demo_employees = fields.Boolean('Demo Employee')
    ins_partner_id = fields.Char(string='Partner Insurance Id')

    # NEW LINES
    last_name = fields.Char()
    first_name = fields.Char()
    other_name = fields.Char()
    company_registration = fields.Char(string='Company Registration')
    company_registration_date = fields.Date(string='Company Registration Date')
    full_address = fields.Text(string='Full Address', compute='_compute_full_address')
    id_number = fields.Char('ID Number')
    nok_ids = fields.One2many('partner_next_of_kin', 'parent_nok_id', string='NoK')

    def check_kyc(self):
        raise UserError('No API available yet. In Development.')

    def compute_total_customer_factor(self):
        for rec in self:
            if self.total_customer_factor >= 10.00:
                total_customer_factor_progress = '10'
            elif self.total_customer_factor >= 9.0:
                total_customer_factor_progress = '9'
            elif self.total_customer_factor >= 8.0:
                total_customer_factor_progress = '8'
            elif self.total_customer_factor >= 7.0:
                total_customer_factor_progress = '7'
            elif self.total_customer_factor >= 6.0:
                total_customer_factor_progress = '6'
            elif self.total_customer_factor >= 5.0:
                total_customer_factor_progress = '5'
            elif self.total_customer_factor >= 4.0:
                total_customer_factor_progress = '4'
            elif self.total_customer_factor >= 3.0:
                total_customer_factor_progress = '3'
            elif self.total_customer_factor >= 2.0:
                total_customer_factor_progress = '2'
            elif self.total_customer_factor >= 1.0:
                total_customer_factor_progress = '1'
            else:
                total_customer_factor_progress = '0'
            rec.write({
                'total_customer_factor_progress': total_customer_factor_progress
            })

    def compute_factor_recency(self):
        for rec in self:
            if self.recency_factor >= 10.00:
                recency_factor_progress = '10'
            elif self.recency_factor >= 9.0:
                recency_factor_progress = '9'
            elif self.recency_factor >= 8.0:
                recency_factor_progress = '8'
            elif self.recency_factor >= 7.0:
                recency_factor_progress = '7'
            elif self.recency_factor >= 6.0:
                recency_factor_progress = '6'
            elif self.recency_factor >= 5.0:
                recency_factor_progress = '5'
            elif self.recency_factor >= 4.0:
                recency_factor_progress = '4'
            elif self.recency_factor >= 3.0:
                recency_factor_progress = '3'
            elif self.recency_factor >= 2.0:
                recency_factor_progress = '2'
            elif self.recency_factor >= 1.0:
                recency_factor_progress = '1'
            else:
                recency_factor_progress = '0'
            rec.write({
                'recency_factor_progress': recency_factor_progress
            })

    def compute_factor_frequency(self):
        for rec in self:
            if self.frequency_factor >= 10.00:
                frequency_factor_progress = '10'
            elif self.frequency_factor >= 9.0:
                frequency_factor_progress = '9'
            elif self.frequency_factor >= 8.0:
                frequency_factor_progress = '8'
            elif self.frequency_factor >= 7.0:
                frequency_factor_progress = '7'
            elif self.frequency_factor >= 6.0:
                frequency_factor_progress = '6'
            elif self.frequency_factor >= 5.0:
                frequency_factor_progress = '5'
            elif self.frequency_factor >= 4.0:
                frequency_factor_progress = '4'
            elif self.frequency_factor >= 3.0:
                frequency_factor_progress = '3'
            elif self.frequency_factor >= 2.0:
                frequency_factor_progress = '2'
            elif self.frequency_factor >= 1.0:
                frequency_factor_progress = '1'
            else:
                frequency_factor_progress = '0'
            rec.write({
                'frequency_factor_progress': frequency_factor_progress
            })

    def compute_factor_monetary(self):
        for rec in self:
            if self.monetary_factor >= 10.00:
                monetary_factor_progress = '10'
            elif self.monetary_factor >= 9.0:
                monetary_factor_progress = '9'
            elif self.monetary_factor >= 8.0:
                monetary_factor_progress = '8'
            elif self.monetary_factor >= 7.0:
                monetary_factor_progress = '7'
            elif self.monetary_factor >= 6.0:
                monetary_factor_progress = '6'
            elif self.monetary_factor >= 5.0:
                monetary_factor_progress = '5'
            elif self.monetary_factor >= 4.0:
                monetary_factor_progress = '4'
            elif self.monetary_factor >= 3.0:
                monetary_factor_progress = '3'
            elif self.monetary_factor >= 2.0:
                monetary_factor_progress = '2'
            elif self.monetary_factor >= 1.0:
                monetary_factor_progress = '1'
            else:
                monetary_factor_progress = '0'
            rec.write({
                'monetary_factor_progress': monetary_factor_progress
            })

    def compute_factor_claims(self):
        for rec in self:
            if self.claims_factor >= 10.00:
                claims_factor_progress = '10'
            elif self.claims_factor >= 9.0:
                claims_factor_progress = '9'
            elif self.claims_factor >= 8.0:
                claims_factor_progress = '8'
            elif self.claims_factor >= 7.0:
                claims_factor_progress = '7'
            elif self.claims_factor >= 6.0:
                claims_factor_progress = '6'
            elif self.claims_factor >= 5.0:
                claims_factor_progress = '5'
            elif self.claims_factor >= 4.0:
                claims_factor_progress = '4'
            elif self.claims_factor >= 3.0:
                claims_factor_progress = '3'
            elif self.claims_factor >= 2.0:
                claims_factor_progress = '2'
            elif self.claims_factor >= 1.0:
                claims_factor_progress = '1'
            else:
                claims_factor_progress = '0'
            rec.write({
                'claims_factor_progress': claims_factor_progress
            })

    def compute_factor_satisfaction(self):
        for rec in self:
            if self.satisfaction_factor >= 10.00:
                satisfaction_factor_progress = '10'
            elif self.satisfaction_factor >= 9.0:
                satisfaction_factor_progress = '9'
            elif self.satisfaction_factor >= 8.0:
                satisfaction_factor_progress = '8'
            elif self.satisfaction_factor >= 7.0:
                satisfaction_factor_progress = '7'
            elif self.satisfaction_factor >= 6.0:
                satisfaction_factor_progress = '6'
            elif self.satisfaction_factor >= 5.0:
                satisfaction_factor_progress = '5'
            elif self.satisfaction_factor >= 4.0:
                satisfaction_factor_progress = '4'
            elif self.satisfaction_factor >= 3.0:
                satisfaction_factor_progress = '3'
            elif self.satisfaction_factor >= 2.0:
                satisfaction_factor_progress = '2'
            elif self.satisfaction_factor >= 1.0:
                satisfaction_factor_progress = '1'
            else:
                satisfaction_factor_progress = '0'
            rec.write({
                'satisfaction_factor_progress': satisfaction_factor_progress
            })

    def compute_factor_wallet_share(self):
        for rec in self:
            if self.wallet_share_factor >= 10.00:
                wallet_share_factor_progress = '10'
            elif self.wallet_share_factor >= 9.0:
                wallet_share_factor_progress = '9'
            elif self.wallet_share_factor >= 8.0:
                wallet_share_factor_progress = '8'
            elif self.wallet_share_factor >= 7.0:
                wallet_share_factor_progress = '7'
            elif self.wallet_share_factor >= 6.0:
                wallet_share_factor_progress = '6'
            elif self.wallet_share_factor >= 5.0:
                wallet_share_factor_progress = '5'
            elif self.wallet_share_factor >= 4.0:
                wallet_share_factor_progress = '4'
            elif self.wallet_share_factor >= 3.0:
                wallet_share_factor_progress = '3'
            elif self.wallet_share_factor >= 2.0:
                wallet_share_factor_progress = '2'
            elif self.wallet_share_factor >= 1.0:
                wallet_share_factor_progress = '1'
            else:
                wallet_share_factor_progress = '0'
            rec.write({
                'wallet_share_factor_progress': wallet_share_factor_progress
            })

    def compute_rfmcsr_one(self):
        # companies = self.env['res.company'].with_user(1).search([('id', '=', self.company_id.id)])
        companies = self.env['res.company'].with_user(1).search([])
        for company in companies:
            frequency_factor_threshold = company.frequency_factor_threshold
            current_now = datetime.now()
            date_range = current_now - timedelta(days=int(366))
            monetary_average = 0.0
            customer_count = 0.0
            customers = len(self.env['res.partner'].with_user(1).search(
                [('company_id', '=', company.id), ('is_company', '=', False), ('non_employee', '=', True)]))
            monetary_sum = sum(self.env['sale.order'].with_user(1).search(
                [('partner_is_company', '=', False), ('company_id', '=', company.id), ('state', '=', 'sale'),
                 ('create_date', '>', date_range)]).mapped('amount_total'))
            if monetary_sum > 0 and customers > 0:
                monetary_average = monetary_sum / customers
            company.write({
                'monetary_factor_threshold': monetary_average
            })
            candidates = self.env['res.partner'].with_user(1).search([('company_id', '=', company.id), ('is_company', '=', False), ('non_employee', '=', True)])
            for candidate in candidates:
                frequency_factor = 0
                recency_factor = 0
                monetary_factor = 0
                claims_factor = 0
                satisfaction_factor = 0
                wallet_share_factor = 0

                # RECENCY
                last_purchase = self.env['sale.order'].with_user(1).search(
                    [('partner_id', '=', candidate.id), ('state', '=', 'sale'), ('create_date', '>', date_range)], limit=1)
                if last_purchase:
                    last_purchase_date = last_purchase.date_order
                    recency_factor = abs((current_now - last_purchase_date).days)
                    recency_factor = (365.4 - recency_factor) / 36.54

                # FREQUENCY
                frequency_factor = self.env['sale.order'].with_user(1).search_count(
                    [('partner_id', '=', candidate.id), ('state', '=', 'sale'), ('create_date', '>', date_range)])
                if frequency_factor != 0 and frequency_factor_threshold != 0:
                    frequency_factor = (frequency_factor / frequency_factor_threshold) * 10

                # MONETARY
                monetary_factor = sum(self.env['sale.order'].with_user(1).search(
                    [('partner_id', '=', candidate.id), ('state', '=', 'sale'), ('create_date', '>', date_range)]).mapped(
                    'amount_total'))
                claim_monetary_factor = monetary_factor
                if monetary_factor != 0 and monetary_average != 0:
                    monetary_factor = monetary_factor / monetary_average
                    if monetary_factor != 0:
                        if monetary_factor < 1 and monetary_average > 0:
                            monetary_factor = 5.0 + monetary_factor
                        if monetary_factor < 1 and monetary_average > 0:
                            monetary_factor = 5.0 - (monetary_factor * 10)

                # CLAIMS
                claims_factor = sum(self.env['claim.details'].with_user(1).search(
                    [('partner_id', '=', candidate.id), ('create_date', '>', date_range)]).mapped('claim_amount'))
                if claims_factor > 0 and claim_monetary_factor > 0:
                    claims_factor = (claims_factor / claim_monetary_factor) * 10
                    claims_factor = 10 - (claims_factor / company.claims_factor_threshold)
                else:
                    claims_factor = 10

                # WALLET_SHARE
                wallet_share_factor_total = sum(self.env['customer.assets'].with_user(1).search([('partner_id', '=', candidate.id)]).mapped('asset_value'))
                wallet_share_factor_active = sum(self.env['customer.assets'].with_user(1).search([('partner_id', '=', candidate.id), ('currently_insured', '=', True)]).mapped('asset_value'))

                if wallet_share_factor_total > 0 and wallet_share_factor_active > 0:
                    wallet_share_factor = (wallet_share_factor_active / wallet_share_factor_total) * 10
                else:
                    wallet_share_factor = 0

                # SATISFACTION
                complaints = self.env['help.ticket'].with_user(1).search_count(
                    [('customer_id', '=', candidate.id), ('request_type', '=', 'complaints'),
                     ('create_date', '>', date_range), ('stage_id.name', 'in', ['Inbox', 'Assigned', 'In Progress'])])
                all_tickets = self.env['help.ticket'].with_user(1).search_count(
                    [('customer_id', '=', candidate.id), ('request_type', '=', 'complaints'),
                     ('create_date', '>', date_range)])
                if all_tickets > 0:
                    if complaints > 0:
                        # raise UserError(len(complaints))
                        satisfaction_factor = 10.00 - (complaints / all_tickets)
                    else:
                        satisfaction_factor = 10.00
                else:
                    satisfaction_factor = 10.00

                # ALL
                total_customer_factor = (frequency_factor + claims_factor + monetary_factor + satisfaction_factor + recency_factor + wallet_share_factor) / 6

                candidate.write({
                    'frequency_factor': frequency_factor,
                    'recency_factor': recency_factor,
                    'monetary_factor': monetary_factor,
                    'claims_factor': claims_factor,
                    'satisfaction_factor': satisfaction_factor,
                    'wallet_share_factor': wallet_share_factor,
                    'total_customer_factor': total_customer_factor,
                })
                candidate.compute_factor_recency()
                candidate.compute_factor_monetary()
                candidate.compute_factor_frequency()
                candidate.compute_factor_claims()
                candidate.compute_factor_satisfaction()
                candidate.compute_factor_wallet_share()
                candidate.compute_total_customer_factor()

    def calculate_age(self):
        companies = self.env['res.company'].with_user(1).search([])
        for company in companies:
            candidates = self.env['res.partner'].with_user(1).search([('company_id', '=', company.id), ('is_company', '=', False), ('non_employee', '=', True)])
            for candidate in candidates:
                birthday = False
                today = date.today()
                birth_date = candidate.date_of_birth
                if birth_date:
                    start_date = datetime.strptime(str(today), "%Y-%m-%d")
                    end_date = datetime.strptime(str(birth_date), "%Y-%m-%d")

                    delta = relativedelta(end_date, start_date)

                    if delta.months == 0 and delta.days == 0:
                        birthday = True
                    candidate.write({
                        'age': abs(int(delta.years)),
                        'birthday': birthday
                    })

    @api.depends('date_of_birth')
    def update_age_one(self):
        for rec in self:
            birthday = False
            today = date.today()
            birth_date = rec.date_of_birth
            if birth_date:
                start_date = datetime.strptime(str(today), "%Y-%m-%d")
                end_date = datetime.strptime(str(birth_date), "%Y-%m-%d")

                delta = relativedelta(end_date, start_date)

                if delta.months == 0 and delta.days == 0:
                    birthday = True
                rec.write({
                    'age': abs(int(delta.years)),
                    'birthday': birthday
                })
# NEW LINES

    @api.depends('street', 'street2')
    def _compute_full_address(self):
        for rec in self:
            if rec.street:
                rec.street = rec.street.upper()
            if rec.street2:
                rec.street2 = rec.street2.upper()
            full_address = ''
            full_address += str(rec.street) + '\r\n' + str(rec.street2) + str(', ') + str(
                rec.city) + '\r\n' + str(rec.state_id.name)
            full_address = full_address.replace('False', '')
            rec.full_address = '\n'.join(el.strip() for el in ((full_address).upper()).split('\n') if el.strip())



class NextOfKin(models.Model):
    _name = 'partner_next_of_kin'

    parent_nok_id = fields.Many2one('res.partner')
    nok_surname = fields.Char(string='NoK Surname')
    nok_first_name = fields.Char(string='NoK First Name')
    nok_other_names = fields.Char(string='NoK Other Names', default=None)
    nok_title = fields.Char(string='NoK Title', default=None)
    nok_date_of_birth = fields.Date(string='Nok Date of Birth')
    nok_gender = fields.Selection([('Male', 'Male'), ('Female', 'Female'), ('Prefer Not to Say', 'Prefer Not to Say')], string='Gender', default=None)
    nok_address = fields.Char('NoK Address')
    nok_email = fields.Char(string='Nok Email')
    nok_phone = fields.Char(string='Nok Phone')
    nok_country_id = fields.Many2one('res.country', string='NoK Country', default=lambda self: self.env['res.country'].search([('name', '=', 'Nigeria')]))
    nok_state_id = fields.Many2one('res.country.state', string='NoK State', store=True, domain="[('country_id', '=', nok_country_id)]")
    nok_lga_id = fields.Many2one('res.country.state.lga', 'lga_code_nok', store=True, domain="[('state_id', '=', nok_state_id)]")
