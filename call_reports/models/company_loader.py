# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from .api_executor import RestAPI
from pprint import pprint
from odoo.exceptions import UserError
import datetime
import random
from dateutil.relativedelta import relativedelta


class Company_Preload(models.Model):
    _inherit = 'res.company'

    ins_processed = fields.Boolean('Processed')
    generate_stats = fields.Boolean('Generate Statistical Data')
    generate_coa = fields.Boolean('Generate Chart of Accounts')
    load_hospitals = fields.Boolean('Load Hospitals')
    load_demo_customers = fields.Boolean('Load Demo Customers')
    load_products = fields.Boolean('Load Products')
    process_approvals = fields.Boolean('Load Demo Approvals')
    companyId = fields.Char('Company Id')
    sequences_created = fields.Boolean('Sequences Created?')
    coa_created = fields.Boolean('Chart of Accounts Created?')
    email_suffix = fields.Char('Login Suffix')
    load_demo_employees = fields.Boolean('Load Demo Employees')
    demo_employees_loaded = fields.Boolean()
    demo_customers_loaded = fields.Boolean()
    products_loaded = fields.Boolean()
    online_signature = fields.Boolean()
    online_payment = fields.Boolean()
    payment_account_id = fields.Char(string='Payment Account')
    payment_bank = fields.Char(string='Payment Bank')
    broker_id = fields.Char(string='Broker Id')

    def action_reprocess(self):
        if self.ins_processed:
            self.write({
                'ins_processed': False
            })

    def create_company_parameters(self):
        # Check if Processed
        if self.env.company.ins_processed:
            raise UserError('Ensure you select the company for processing as the active company.')
        # Set the company as processed
        self.write({
            'ins_processed': True
        })

        # Create Sequences
        if not self.sequences_created:
            call_reports_sequence = self.env['ir.sequence'].create(
                {
                    'code': 'call.report',
                    'name': 'Call Report Sequence',
                    'implementation': 'standard',
                    'active': True,
                    'padding': 5,
                    'prefix': 'CR-',
                    'number_increment': 1,
                    'number_next_actual': 1,
                    'company_id': self.env.company.id
                })

            claims_sequence = self.env['ir.sequence'].create(
                {
                    'code': 'claim.details',
                    'name': 'Claims Sequence',
                    'implementation': 'standard',
                    'active': True,
                    'padding': 5,
                    'prefix': 'CLM/%(year)s/',
                    'number_increment': 1,
                    'number_next_actual': 1,
                    'company_id': self.env.company.id
                })
            endorsements_sequence = self.env['ir.sequence'].create(
                {
                    'code': 'endorsements',
                    'name': 'Endorsements Sequence',
                    'implementation': 'standard',
                    'active': True,
                    'padding': 5,
                    'prefix': 'ED/%(year)s/',
                    'number_increment': 1,
                    'number_next_actual': 1,
                    'company_id': self.env.company.id
                })
            helpdesk_tkt_sequence = self.env['ir.sequence'].create(
                {
                    'code': 'help.ticket',
                    'name': 'Helpdesk Sequence',
                    'implementation': 'standard',
                    'active': True,
                    'padding': 5,
                    'prefix': 'TKT',
                    'number_increment': 1,
                    'number_next_actual': 1,
                    'company_id': self.env.company.id
                })
            policy_sequence = self.env['ir.sequence'].create(
                {
                    'code': 'insurance.policy',
                    'name': 'Policy Details',
                    'implementation': 'standard',
                    'active': True,
                    'padding': 5,
                    'prefix': 'POL/%(year)s/',
                    'number_increment': 1,
                    'number_next_actual': 1,
                    'company_id': self.env.company.id
                })
        self.write({
            'sequences_created': True
        })

        if self.generate_coa:
            if not self.coa_created:
            # Create chart of Accounts
                out_payment_car = self.env['account.account'].create(
                    {
                        'code': '101000',
                        'name': 'Current Assets',
                        'account_type': 'asset_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_arp = self.env['account.account'].create(
                    {
                        'code': '101300',
                        'name': 'Account Receivable (PoS)',
                        'account_type': 'asset_receivable',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_sps = self.env['account.account'].create(
                    {
                        'code': '101401',
                        'name': 'Bank Suspense Account',
                        'account_type': 'asset_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_osr = self.env['account.account'].create(
                    {
                        'code': '101402',
                        'name': 'Outstanding Receipts',
                        'account_type': 'asset_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_osp = self.env['account.account'].create(
                    {
                        'code': '101403',
                        'name': 'Outstanding Payments',
                        'account_type': 'asset_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_bbk = self.env['account.account'].create(
                    {
                        'code': '101404',
                        'name': 'Bank',
                        'account_type': 'asset_cash',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_bad = self.env['account.account'].create(
                    {
                        'code': '101405',
                        'name': 'Bad Debt',
                        'account_type': 'asset_cash',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_csh = self.env['account.account'].create(
                    {
                        'code': '101501',
                        'name': 'Cash',
                        'account_type': 'asset_cash',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_lit = self.env['account.account'].create(
                    {
                        'code': '101701',
                        'name': 'Liquidity Transfer',
                        'account_type': 'asset_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_stv = self.env['account.account'].create(
                    {
                        'code': '110100',
                        'name': 'Stock Valuation',
                        'account_type': 'asset_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_sti = self.env['account.account'].create(
                    {
                        'code': '110200',
                        'name': 'Stock Interim (Received)',
                        'account_type': 'asset_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_sid = self.env['account.account'].create(
                    {
                        'code': '110300',
                        'name': 'Stock Interim (Delivered)',
                        'account_type': 'asset_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_rcv = self.env['account.account'].create(
                    {
                        'code': '121000',
                        'name': 'Account Receivable',
                        'account_type': 'asset_receivable',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_ptr = self.env['account.account'].create(
                    {
                        'code': '121100',
                        'name': 'Products to receive',
                        'account_type': 'asset_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_tap = self.env['account.account'].create(
                    {
                        'code': '131000',
                        'name': 'Tax Paid',
                        'account_type': 'asset_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_tar = self.env['account.account'].create(
                    {
                        'code': '132000',
                        'name': 'Tax Receivable',
                        'account_type': 'asset_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_prep = self.env['account.account'].create(
                    {
                        'code': '141000',
                        'name': 'Prepayments',
                        'account_type': 'asset_prepayments',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_fia = self.env['account.account'].create(
                    {
                        'code': '151000',
                        'name': 'Fixed Asset',
                        'account_type': 'asset_fixed',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_nca = self.env['account.account'].create(
                    {
                        'code': '191000',
                        'name': 'Non-current assets',
                        'account_type': 'asset_non_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_cul = self.env['account.account'].create(
                    {
                        'code': '201000',
                        'name': 'Current Liabilities',
                        'account_type': 'liability_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_pyb = self.env['account.account'].create(
                    {
                        'code': '211000',
                        'name': 'Account Payable',
                        'account_type': 'liability_payable',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_claim = self.env['account.account'].create(
                    {
                        'code': '211110',
                        'name': 'Claims Payable',
                        'account_type': 'liability_payable',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_btr = self.env['account.account'].create(
                    {
                        'code': '211100',
                        'name': 'Bills to Receive',
                        'account_type': 'liability_current',
                        'reconcile': True,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_taxr = self.env['account.account'].create(
                    {
                        'code': '251000',
                        'name': 'Tax Received',
                        'account_type': 'liability_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_tapa = self.env['account.account'].create(
                    {
                        'code': '252000',
                        'name': 'Tax Payable',
                        'account_type': 'liability_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_lnc = self.env['account.account'].create(
                    {
                        'code': '291000',
                        'name': 'Non-current Liabilities',
                        'account_type': 'liability_non_current',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_cap = self.env['account.account'].create(
                    {
                        'code': '301000',
                        'name': 'Capital',
                        'account_type': 'equity',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_divi = self.env['account.account'].create(
                    {
                        'code': '302000',
                        'name': 'Dividends',
                        'account_type': 'equity',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_sale = self.env['account.account'].create(
                    {
                        'code': '400000',
                        'name': 'Product Sales',
                        'account_type': 'income',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_fxg = self.env['account.account'].create(
                    {
                        'code': '441000',
                        'name': 'Foreign Exchange Gain',
                        'account_type': 'income',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_operating').ids)],
                        'company_id': self.id
                    })
                out_payment_cdg = self.env['account.account'].create(
                    {
                        'code': '442000',
                        'name': 'Cash Difference Gain',
                        'account_type': 'income',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_cdig = self.env['account.account'].create(
                    {
                        'code': '443000',
                        'name': 'Cash Discount Gain',
                        'account_type': 'income',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                        'company_id': self.id
                    })
                out_payment_oti = self.env['account.account'].create(
                    {
                        'code': '450000',
                        'name': 'Other Income',
                        'account_type': 'income_other',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_cogs = self.env['account.account'].create(
                    {
                        'code': '500000',
                        'name': 'Cost of Goods Sold',
                        'account_type': 'expense_direct_cost',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_claex = self.env['account.account'].create(
                    {
                        'code': '600000',
                        'name': 'Expenses',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_operating').ids)],
                        'company_id': self.id
                    })
                out_payment_poe = self.env['account.account'].create(
                    {
                        'code': '611000',
                        'name': 'Purchase of Equipments',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_operating').ids)],
                        'company_id': self.id
                    })
                out_payment_rent = self.env['account.account'].create(
                    {
                        'code': '612000',
                        'name': 'Rent',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                        'company_id': self.id
                    })
                out_payment_bafe = self.env['account.account'].create(
                    {
                        'code': '620000',
                        'name': 'Bank Fees',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                        'company_id': self.id
                    })
                out_payment_salex = self.env['account.account'].create(
                    {
                        'code': '630000',
                        'name': 'Salary Expenses',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_financing').ids)],
                        'company_id': self.id
                    })
                out_payment_fexl = self.env['account.account'].create(
                    {
                        'code': '641000',
                        'name': 'Foreign Exchange Loss',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_operating').ids)],
                        'company_id': self.id
                    })
                out_payment_cdlo = self.env['account.account'].create(
                    {
                        'code': '642000',
                        'name': 'Cash Difference Loss',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_financing').ids)],
                        'company_id': self.id
                    })
                out_payment_lss = self.env['account.account'].create(
                    {
                        'code': '643000',
                        'name': 'Cash Discount Loss',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                        'company_id': self.id
                    })
                out_payment_claex = self.env['account.account'].create(
                    {
                        'code': '650000',
                        'name': 'Claim Payouts',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_operating').ids)],
                        'company_id': self.id
                    })
                out_payment_rdex = self.env['account.account'].create(
                    {
                        'code': '961000',
                        'name': 'RD Expenses',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': False,
                        'company_id': self.id
                    })
                out_payment_salex = self.env['account.account'].create(
                    {
                        'code': '962000',
                        'name': 'Sales Expenses',
                        'account_type': 'expense',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                        'company_id': self.id
                    })
                out_payment_upl = self.env['account.account'].create(
                    {
                        'code': '999999',
                        'name': 'Undistributed Profits/Losses',
                        'account_type': 'equity_unaffected',
                        'reconcile': False,
                        'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                        'company_id': self.id
                    })

                # Create journals

                out_jnr_sir = self.env['account.journal'].create(
                    {
                        'type': 'sale',
                        'name': 'Customer Invoices',
                        'default_account_id': out_payment_sale.id,
                        'refund_sequence': True,
                        'code': 'INV',
                        'currency_id': self.currency_id.id,
                        'company_id': self.id
                    })

                out_jnr_bill = self.env['account.journal'].create(
                    {
                        'type': 'purchase',
                        'name': 'Claims',
                        'default_account_id': out_payment_claex.id,
                        'refund_sequence': False,
                        'code': 'CLM',
                        'currency_id': self.currency_id.id,
                        'company_id': self.id
                    })

                out_jnr_csh = self.env['account.journal'].create(
                    {
                        'type': 'bank',
                        'name': 'Customer Payments',
                        'default_account_id': out_payment_bbk.id,
                        'suspense_account_id': out_payment_sps.id,
                        'profit_account_id': out_payment_bbk.id,
                        'loss_account_id': out_payment_lss.id,
                        'payment_sequence': True,
                        'code': 'PAY',
                        'currency_id': self.currency_id.id,
                        'company_id': self.id
                    })

            # Add default accounts
            get_incoming = self.env['account.payment.method.line'].with_user(1).search(
                [('journal_id', '=', out_jnr_csh.id), ('payment_method_id', '=', 1)], limit=1)
            get_incoming.write({
                'payment_account_id': out_payment_osr.id
            })
            get_outgoing = self.env['account.payment.method.line'].with_user(1).search(
                [('journal_id', '=', out_jnr_csh.id), ('payment_method_id', '=', 2)], limit=1)
            get_outgoing.write({
                'payment_account_id': out_payment_osp.id
            })

            # Set User Defaults
            self.env["psp.config.settings"].set_values()
            # self.env["res.config.settings"].set_values()

            self.write({
                'coa_created': True
            })

        # COPY LOCAL GOVERNMENTS PER COMPANY
        lgas = self.env['res.country.state.lga'].with_user(1).search([('company_id', '=', False)])
        if len(lgas) == 0:
            raise UserError('Ensure this is run by a user with Yebo Operations access and the default company is selected as well.1.')
        for lga in lgas:
            new_lga = lga.copy()
            new_lga.write({
                'company_id': self.id
            })

        # COPY HOSPITALS PER COMPANY
        if self.load_hospitals:
            hospitals = self.env['hospitals.lga'].search(
                [('company_id', '=', False)])
            if len(hospitals) == 0:
                raise UserError(
                    'Ensure this is run by a user with Yebo Operations access and the default company is selected as well.2.')
            else:
                for hospital in hospitals:
                    new_hospital = hospital.copy()
                    new_hospital.write({
                        'company_id': self.id
                    })

        # LOAD DEMO CUSTOMERS
        if self.load_demo_customers and not self.demo_customers_loaded:
            search_demo_customers = self.env['res.partner'].with_user(1).search(
                [('company_id.name', '=', 'LOGISTIC INSURANCE LIMITED'), ('demo_customer', '=', True)])
            mixin = 1
            tags = self.env['res.partner.category'].search([('name', '=', 'Customer')], limit=1)
            ids = []
            for tag in tags:
                ids.append(tag.id)
            for search_demo_customer in search_demo_customers:
                lga = search_demo_customer.lga_id.name
                customer_lga = self.env['res.country.state.lga'].with_user(1).search([('company_id', '=', self.id), ('name', '=', lga)], limit=1)
                # employee_1 = self.env['hr.employee'].with_user(1).search([('company_id', '=', self.id), ('name', '=', 'Zainab Bello')])
                # employee_2 = self.env['hr.employee'].with_user(1).search([('company_id', '=', self.id), ('name', '=', 'Babatunde Taiwo')])
                # if mixin < 3:
                #     employee_id = employee_2.id
                # else:
                #     employee_id = employee_1.id
                copy_search = search_demo_customer.copy()
                copy_search.write({
                    'company_id': self.id,
                    'name': search_demo_customer.name,
                    'non_employee': True,
                    # 'ins_employee_id': employee_id,
                    'lga_id': customer_lga.id

                })
                # if mixin > 4:
                #     mixin = 1
                # communication_type = False
                # if mixin == int(1):
                #     communication_type = 'Email to '
                # if mixin == int(2):
                #     communication_type = 'Call to '
                # if mixin == int(3):
                #     communication_type = 'Group Meeting with '
                # if mixin == int(4):
                #     communication_type = 'Visit with '

                # mixin_model = self.env['mail.activity']
                # mixin_model.with_user(1).create({
                #     'res_model_id': 85,
                #     'res_id': copy_search.id,
                #     'activity_type_id': mixin,
                #     'summary': str(communication_type) + str(copy_search.name)
                # })
                # mixin = mixin + 1
                search_demo_accounts = self.env['res.partner.bank'].with_user(1).search(
                    [('partner_id', '=', search_demo_customer.id)])
                if search_demo_accounts:
                    for search_demo_account in search_demo_accounts:
                        new_account = search_demo_account.copy()
                        rand_acct = random.randint(1000000000, 9999999999)
                        new_account.write({
                            'partner_id': copy_search.id,
                            'acc_number': str(rand_acct)
                        })
            self.write({
                'demo_customers_loaded': True
            })

        # COPY PRODUCTS PER COMPANY
        if self.load_products and not self.products_loaded:
            products = self.env['product.template'].search([('company_id', '=', False), ('default_code', '!=', False)])
            if len(products) == 0:
                raise UserError('Ensure this is run by a user with Yebo Operations access and the default company is selected as well.3.')
            else:
                for product in products:
                    new_product = product.copy()
                    new_product.write({
                        'company_id': self.id,
                        'name': product.name,
                        'default_code': str(product.default_code) + str('00') + str(int(self.id)),
                        'sub_asset': False
                    })

                sub_products = self.env['product.template'].search([('company_id', '=', False), ('sub_asset', '!=', False)])
                for sub_product in sub_products:
                    new_sub_product = sub_product.copy()
                    new_sub_product.write({
                        'company_id': self.id,
                        'name': sub_product.name
                    })
            self.write({
                'products_loaded': True
            })

        # COPY DEMO APPROVALS PER COMPANY
            if self.process_approvals:
                approvals = self.env['approval.matrix'].search(
                    [('company_id', '=', int(1))])
                if len(approvals) == 0:
                    raise UserError(
                        'Ensure this is run by a user with Yebo Operations access and the default company is selected as well. 4.')
                else:
                    for approval in approvals:
                        product = self.env['product.template'].search([('name', '=', approval.product_id.name), ('company_id', '=', self.id)])
                        approver = self.env['hr.employee'].search([('name', '=', 'Morenike R Ayodele'), ('company_id', '=', self.id)])
                        # raise UserError(approver.name)
                        new_approval = approval.copy()
                        new_approval.write({
                            'company_id': self.id,
                            'approval_type': approval.approval_type,
                            'approval_level': approval.approval_level,
                            'trigger_amount_0': approval.trigger_amount_0,
                            'approver_1_id': approver.id,
                            'product_id': product.id
                        })

        # CREATE EMPLOYEES FOR DEMO COMPANY
        if self.load_demo_employees and not self.demo_employees_loaded:
            company_ids = []
            company_id = self.env.company.id
            company_ids.append(company_id)
            email_suffix = str(self.env.company.email_suffix)
            if not email_suffix:
                raise UserError('Please enter a valid email suffix')
            search_demo_contact_employees = self.env['res.partner'].with_user(1).search([('company_id.name', '=', 'LOGISTIC INSURANCE LIMITED'), ('demo_employee', '=', True)])
            for search_demo_contact_employee in search_demo_contact_employees:
                base_email = search_demo_contact_employee.email
                copy_partner_base = search_demo_contact_employee.copy()
                copy_partner_base.write({
                    'company_id': self.env.company.id,
                    'company_name': self.env.company.name,
                    'email': str(base_email) + str(email_suffix),
                    'name': search_demo_contact_employee.name
                })
                search_demo_base_users = self.env['res.users'].with_user(1).search([('company_id.name', '=', 'LOGISTIC INSURANCE LIMITED'), ('login', '=', base_email)])
                for search_demo_base_user in search_demo_base_users:
                    copy_user_base = search_demo_base_user.copy()
                    copy_user_base.write({
                        'name': search_demo_contact_employee.name,
                        'company_id': self.env.company.id,
                        'company_ids': [(6, 0, company_ids)],
                        'login': str(base_email) + str(email_suffix),
                        'password': 'password1'
                    })

                    search_demo_base_employees = self.env['hr.employee'].with_user(1).search([('company_id.name', '=', 'LOGISTIC INSURANCE LIMITED'), ('work_email', '=', base_email)])
                    for search_demo_base_employee in search_demo_base_employees:
                        base_department = self.env['hr.department'].with_user(1).search([('company_id.name', '=', 'LOGISTIC INSURANCE LIMITED'), ('name', '=', search_demo_base_employee.department_id.name)])
                        copy_user_base_employee = search_demo_base_employee.copy()
                        copy_user_base_employee.write({
                            'name': search_demo_contact_employee.name,
                            'company_id': self.env.company.id,
                            'department_id': base_department.id,
                            'work_email': str(base_email) + str(email_suffix),
                            'user_id': copy_user_base.id
                        })
            self.write({
                'demo_employees_loaded': True
            })

        # GENERATE STATISTICAL DATA FOR PRODUCTS AND LOCATIONS
        if self.generate_stats:
            product_stats = self.env['product.template'].search([('company_id', '=', self.id)])
            # count_products = 0
            for product_stat in product_stats:
                num_sales = random.randint(30, 300)
                num_frauds = random.randint(0, int(num_sales/(random.randint(10, 15))))
                num_lost = random.randint(0, int(num_sales/(random.randint(10, 15))))
                num_stolen = random.randint(0, int(num_sales / (random.randint(10, 15))))
                num_damaged = random.randint(0, int(num_sales / (random.randint(10, 15))))
                upper_premium_threshold = (random.randint(110, 300))/1000
                lower_premium_threshold = upper_premium_threshold - (random.randint(10, 100))/1000
                personal_weighting = (random.random() / 3)
                location_weighting = (random.random() / 3)
                quotation_percentage = (random.randint(5, 30)) / 100
                product_stat.write({
                    'num_sales': num_sales,
                    'num_frauds': num_frauds,
                    'num_lost': num_lost,
                    'num_stolen': num_stolen,
                    'num_damaged': num_damaged,
                    'num_claims': num_lost + num_stolen + num_damaged,
                    'upper_premium_threshold': upper_premium_threshold,
                    'lower_premium_threshold': lower_premium_threshold,
                    'personal_weighting': personal_weighting,
                    'location_weighting': location_weighting,
                    'quotation_percentage': quotation_percentage,
                    'product_weighting': 1 - (personal_weighting + location_weighting)

                })

            lga_stats = self.env['res.country.state.lga'].with_user(1).search([('company_id', '=', self.id)])
            for lga_stat in lga_stats:
                num_sales = random.randint(6, 40)
                num_frauds = random.randint(0, int(num_sales/(random.randint(1, 5))))
                num_lost = random.randint(0, int(num_sales/(random.randint(1, 5))))
                num_stolen = random.randint(0, int(num_sales / (random.randint(1, 5))))
                num_damaged = random.randint(0, int(num_sales / (random.randint(1, 5))))
                lga_stat.write({
                    'num_sales': num_sales,
                    'num_frauds': num_frauds,
                    'num_lost': num_lost,
                    'num_stolen': num_stolen,
                    'num_damaged': num_damaged,
                    'num_claims': num_lost + num_stolen + num_damaged
                })

        # POPULATE ACTUARIAL TABLE
            act_stat_counter = 0
            while act_stat_counter == 0:
                act_stat = self.env['life.actuarial']
                no_of_lives_m = 100000
                no_of_lives_f = 100000
                life_expectancy_m = 74.12
                life_expectancy_f = 78.19
                act_stat.with_user(1).create({
                    'company_id': self.id,
                    'exact_age': act_stat_counter,
                    'death_probability_m': random.random(),
                    'death_probability_f': random.random(),
                    'no_of_lives_m': no_of_lives_m,
                    'no_of_lives_f': no_of_lives_f,
                    'life_expectancy_m': life_expectancy_m,
                    'life_expectancy_f': life_expectancy_f
                })
                act_stat_counter = 1

            while 0 < act_stat_counter < 121:
                death_probability_m = random.random()/100
                death_probability_f = random.random()/100
                no_of_lives_m = int(no_of_lives_m - random.randint(1, 100))
                no_of_lives_f = int(no_of_lives_f - random.randint(1, 100))
                life_expectancy_m = int(life_expectancy_m) - random.random()
                life_expectancy_f = int(life_expectancy_f) - random.random()

                act_stat.with_user(1).create({
                    'company_id': self.id,
                    'exact_age': act_stat_counter,
                    'death_probability_m': death_probability_m,
                    'death_probability_f': death_probability_f,
                    'no_of_lives_m': no_of_lives_m,
                    'no_of_lives_f': no_of_lives_f,
                    'life_expectancy_m': abs(life_expectancy_m),
                    'life_expectancy_f': abs(life_expectancy_f)
                })
                act_stat_counter = act_stat_counter + 1

    def action_publish_company(self):
        self.ensure_one()
        restapi = RestAPI()
        data_object = self.build_restapi_data()
        response = restapi.execute(data_object['URL'], type=data_object['METHOD'], data=data_object['data'])
        # print("API RESPONSE ----> ", response)
        print("API RESPONSE ----> ", response.get('data'))
        if 'create_cover' in data_object['URL']:
            data = {"coverId": response.get('data').get('coverId')}
            self.write(data)

        else:
            # 'create_company' in data_object['URL']
            data = {"companyId": response.get('data').get('companyId')}
            self.write(data)


    def build_restapi_data(self) -> dict:
        return {"data": {"name": self.name, "address": self.full_address, "phone": self.mobile},
                "URL": "/api/v1/create_company",
                "METHOD": 'POST'}


class PSPConfigSettings(models.TransientModel):
    _name = 'psp.config.settings'
    _inherit = 'res.config.settings'

    def set_values(self):
        super(PSPConfigSettings, self).set_values()
        acct_p = self.env['account.account'].search(
            [('name', '=', 'Account Payable'), ('company_id', '=', self.env.company.id)], limit=1)
        acct_r = self.env['account.account'].search(
            [('name', '=', 'Account Receivable'), ('company_id', '=', self.env.company.id)], limit=1)
        acct_e = self.env['account.account'].search(
            [('name', '=', 'Claim Payouts'), ('company_id', '=', self.env.company.id)], limit=1)

        country_default = self.env['res.country'].search(
            [('phone_code', '=', int(234))], limit=1)

        irdefault = self.env['ir.default']

        # Partner defaults
        default_rec = irdefault.with_user(1).set('res.partner', 'property_account_receivable_id', acct_r.id, '', self.env.company.id)
        default_pay = irdefault.with_user(1).set('res.partner', 'property_account_payable_id', acct_p.id, '', self.env.company.id)
        default_exp = irdefault.with_user(1).set('res.partner', 'property_account_expense_id', acct_e.id, '', self.env.company.id)
        default_country_id = irdefault.with_user(1).set('res.partner', 'country_default_id', country_default.id, '', self.env.company.id)
        default_country = irdefault.with_user(1).set('res.partner', 'country_id', 163, '', self.env.company.id)

        # Company defaults
        default_pay_term = irdefault.with_user(1).set('res.partner', 'property_payment_term_id', 1, '', self.env.company.id)
        default_quot = irdefault.with_user(1).set('res.config.settings', 'use_quotation_validity_days', True, '', self.env.company.id)
        default_quot_validity = irdefault.with_user(1).set('res.config.settings', 'quotation_validity_days', 30, '', self.env.company.id)
        default_currency = irdefault.with_user(1).set('res.company', 'currency_id', 120, '', self.env.company.id)

        # Set non customers on the company if exists
        payables = int(
            self.env['ir.default'].with_user(self.create_uid.id).get('res.partner', 'property_account_payable_id', company_id=self.env.company.id))
        receivables = int(
            self.env['ir.default'].with_user(self.create_uid.id).get('res.partner', 'property_account_receivable_id', company_id=self.env.company.id))
        claims = int(
            self.env['ir.default'].with_user(self.create_uid.id).get('res.partner', 'property_account_expense_id', company_id=self.env.company.id))
        # NON_DEMO CUSTOMERS
        search_employees = self.env['res.partner'].search([('company_id', '=', self.env.company.id), ('demo_customer', '=', False)])
        tags = self.env['res.partner.category'].search([('name', '=', 'Staff')], limit=1)
        for search_employee in search_employees:
            ids = []
            for tag in tags:
                ids.append(tag.id)
            search_employee.with_user(self.create_uid.id).write({
                'non_employee': False,
                'property_account_receivable_id': receivables,
                'property_account_payable_id': payables,
                'property_account_expense_id': claims,
                'category_id': [(6, 0, ids)]
            })
            group_base = self.env.ref('base.group_no_one', False)
            group_base.write({'users': [(3, search_employee.id)]})

        # DEMO CUSTOMERS
        search_employees_demos = self.env['res.partner'].search([('company_id', '=', self.env.company.id), ('demo_customer', '=', True)])
        for search_employees_demo in search_employees_demos:
            search_employees_demo.with_user(self.create_uid.id).write({
                'property_account_receivable_id': receivables,
                'property_account_expense_id': claims,
                'property_account_payable_id': payables
            })

        # FOR MY COMPANY EMPLOYEES
        search_employee_sets_1 = self.env['res.partner'].search([('company_id', '=', False), ('non_employee', '=', True)])
        for search_employee_set_1 in search_employee_sets_1:
            search_employee_set_1.write({
                'non_employee': False
            })

        search_employee_sets = self.env['res.partner'].search([('company_id', '=', int(1)), ('non_employee', '=', True)])
        for search_employee_set in search_employee_sets:
            search_employee_set.write({
                'non_employee': False
            })


class BaseAuto(models.Model):
    _inherit = 'base.automation'

    internal = fields.Boolean('Internal')


class PartnerBank(models.Model):
    _inherit = 'res.partner.bank'

    ins_acct_type = fields.Char(string='Customer Account Type')
    selected_account = fields.Boolean('Selected Bank')

