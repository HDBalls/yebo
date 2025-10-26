from odoo import _, api, models, fields, SUPERUSER_ID
import datetime
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta


class InTransactions(models.Model):
    _name = 'in.transactions'
    _description = 'Electronic Transactions'

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    create_date = fields.Datetime(string='Create Date', store=True,
                                  default=fields.Datetime.now)
    customer_name = fields.Many2one(related='policy_id.partner_id', string='Customer Name')
    company_id = fields.Many2one(related='policy_id.company_id', string='Company')
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    payment_amount = fields.Monetary('Payment Amount')
    ref = fields.Char('Reference')
    transaction_datetime = fields.Datetime(string='Date Payment Received', store=True, default=fields.Datetime.now)
    channel = fields.Char('Channel')
    payer_name = fields.Char('Payer Name')
    phone_number = fields.Char('Phone Number')
    email = fields.Char('Email')
    payment_provider = fields.Char('Payment Provider')
    service_id = fields.Char('Service ID')
    debit_credit_note = fields.Char('Debit/Credit Note Number')
    policy_id = fields.Many2one('insurance.policy', string='Policy')
    start_date = fields.Datetime(related='policy_id.start_date', string='Start Date')
    close_date = fields.Datetime(related='policy_id.close_date', string='End Date')
    amount = fields.Monetary(related='policy_id.amount', string='Total Premium')
    broker_amount = fields.Float(string='Premium to Broker', store=True)
    insurer_amount = fields.Float(string='Premium to Insurer', store=True)
    foreign_broker_amount = fields.Float(string='Premium to Foreign Broker', store=True)
    net_premium = fields.Float(string='Net Premium', store=True)
    total_premium = fields.Float(string='Total Premium', store=True)
    firs_amount = fields.Float(string='Premium to FIRS', store=True)
    co_broker_amount = fields.Float(string='Premium to Co Broker', store=True)
    reporting_broker_amount = fields.Float(string='Premium to Reporting Broker', store=True)
    claims_paid = fields.Float(string='Premium to Reporting Broker', store=True)
    client_bank = fields.Char(string='Client Paying Bank')
    client_bank_acct = fields.Char(string='Client Paying Bank Account')
    product_id = fields.Many2one(related='policy_id.policy_type', string='Policy Type', store=True)
    in_standard_tariff_commission = fields.Float(related='product_id.standard_tariff_commission')
    in_management_fee_commission = fields.Float(related='product_id.management_fee_commission')

    @api.model_create_multi
    def create(self, vals_list):
        rec = super(InTransactions, self).create(vals_list)
        rec.run_statutory_calculations()

        return rec

    def run_statutory_calculations(self):
        vat = self.amount * .05
        standard_tariff_commission = self.amount * self.in_standard_tariff_commission
        management_fee_commission = self.amount * self.in_management_fee_commission
        total_premium = self.reporting_broker_amount + self.co_broker_amount + self.foreign_broker_amount
        net_premium = total_premium - standard_tariff_commission

        self.write({
            'firs_amount': vat,
            'broker_amount': standard_tariff_commission,
            'management_fee': management_fee_commission,
            'total_premium': total_premium,
            'net_premium': net_premium
        })

        return

    management_fee = fields.Float(string='Mangagement Fee', store=True)
