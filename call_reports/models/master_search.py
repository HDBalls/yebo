# -*- coding: utf-8 -*-

from odoo import fields, models, api, _
from odoo.exceptions import UserError
from psycopg2 import sql



class MasterSearch(models.Model):
    _name = 'master.search'
    _description = "Model for master search"
    _rec_name = 'name'
    _order = "create_date desc"

    name = fields.Char(string="Name", default=lambda self: _('Search'))
    res_customers_id = fields.Many2many('res.partner',
                                        'res_customers_search_rel',
                                        'res_customers_id', 'search_id',
                                        string="Locations")
    search_string = fields.Char(string="Search")
    search_mode = fields.Selection(
        [('all', 'All'), ('active', 'Active'), ('inactive', 'Inactive')],
        string="Search Mode", default="active")
    # search_by = fields.Selection(
    #     [('any', 'Any'), ('customer', 'Customer'), ('product', 'Product'), ('policy', 'Policies'),
    #      ('sale details', 'Sale'), ('claim', 'Claims'),
    #      ('purchase details', 'Purchase'),
    #      ('transaction details', 'Inventory'),
    #      ('account details', 'Accounting')],
    #     string="Search By", default='any')
    search_by = fields.Selection(
        [('any', 'Any'), ('customers', 'Customers'), ('sale details', 'Sales'), ('opportunity details', 'Leads'), ('policy', 'Policies'), ('claim', 'Claims'), ('account details', 'Accounting'), ('ticket', 'Tickets'),
          ('call reports', 'Call Reports')],
        string="Search By", default='any')
    master_search_ids = fields.Many2many('master.search',
                                         'master_search_self_rel', 'search_id',
                                         'search_id1',
                                         compute="_get_recent_searches",
                                         limit=1)
    history_count = fields.Integer(string="History Count",
                                   compute="_get_history_count")
    customer_ids = fields.Many2many('res.partner', 'master_search_company_rel',
                                    'search_id', 'company_id')
    product_ids = fields.Many2many('product.template',
                                   'master_search_product_rel', 'search_id',
                                   'company_id')

    # transaction_details = fields.Many2many('stock.picking',
    #                                        'master_search_transaction_details_rel',
    #                                        'search_id',
    #                                        'company_id', string="Inventory")
    customer_count = fields.Integer(string="Company Count",
                                    compute="_get_operator_count")
    product_count = fields.Integer(string="Product Count",
                                   compute="_get_product_count")
    callreport_count = fields.Integer(string="Call Report Count",
                                   compute="_get_callreport_count")
    policy_count = fields.Integer(string="Policy Count",
                                   compute="_get_policy_count")
    claim_count = fields.Integer(string="Claim Count",
                                  compute="_get_claim_count")
    ticket_count = fields.Integer(string="Ticket Count",
                                 compute="_get_ticket_count")
    opportunity_count = fields.Integer(string="Opportunity Count",
                                  compute="_get_opportunity_count")
    transaction_count = fields.Integer(string="Transaction Count",
                                       compute="_get_transaction_count")
    sale_count = fields.Integer(string="Sale Count", compute="_get_sale_count")
    purchase_count = fields.Integer(string="Sale Count",
                                    compute="_get_purchase_count")
    account_count = fields.Integer(string="Account Count",
                                   compute="_get_account_count")
    user_id = fields.Many2one('res.users', string="User",
                              default=lambda self: self.env.user)
    match_entire = fields.Boolean(string="Match entire sentence", default=True)
    sale_details = fields.Many2many('sale.order',
                                    'master_search_sale_details_rel',
                                    'search_id',
                                    'company_id', string="Sale")
    # purchase_details = fields.Many2many('purchase.order',
    #                                     'master_search_purchase_details_rel',
    #                                     'search_id',
    #                                     'company_id', string="Sale")
    account_details = fields.Many2many('account.move',
                                       'master_search_account_details_rel',
                                       'search_id',
                                       'company_id', string="Account")
    opportunity_ids = fields.Many2many('crm.lead',
                                       'master_search_opportunity_details_rel',
                                       'search_id',
                                       'company_id', string="Opportunities")
    # NEW
    policy_ids = fields.Many2many('insurance.policy',
                                   'master_search_policy_rel', 'search_id',
                                   'company_id')
    claim_ids = fields.Many2many('claim.details',
                                   'master_search_claim_rel', 'search_id',
                                   'company_id')
    # policy_ids = fields.Many2many('insurance.policy',
    #                               'master_search_policy_rel', 'search_id',
    #                               'company_id')
    ticket_ids = fields.Many2many('help.ticket',
                                 'master_ticket_claim_rel', 'search_id',
                                 'company_id')
    callreport_ids = fields.Many2many('call.report',
                                      'master_search_callreport_rel', 'search_id',
                                      'company_id')

    # lead_ids = fields.Many2many('crm.lead',
    #                               'master_lead_claim_rel', 'search_id',
    #                               'company_id')

    @api.depends('search_string')
    def _get_recent_searches(self):
        """ Get recent searches """
        # unlink search result with empty string
        try:
            current_id = self.id if isinstance(self.id, int) \
                else self._origin.id
        except:
            current_id = False
            pass
        empty_search = self.env['master.search'].search(
            [('search_string', 'in', ['', False]),
             ('id', 'not in', [current_id, False]
             if current_id else [False])])
        if empty_search:
            empty_search.unlink()
        # get search histories avoid null strings
        recent_searches = self.env['master.search'].search([
            ('search_string', 'not in', ['', False])])
        # commended for viewing last search
        # self.master_search_ids = recent_searches.filtered(
        #     lambda x: x.id != self.id) if self.id else recent_searches
        self.master_search_ids = recent_searches

    def action_unlink_search(self):
        """ Unlink search """
        self.unlink()
        action = self.env.ref('call_reports.master_search_action').read()[0]
        return action

    @api.depends('master_search_ids')
    def _get_history_count(self):
        """ Get history count """
        self.history_count = len(self.master_search_ids)

    @api.depends('product_ids')
    def _get_product_count(self):
        """ Get product count """
        self.product_count = len(self.product_ids)

    @api.depends('policy_ids')
    def _get_policy_count(self):
        """ Get policy count """
        self.policy_count = len(self.policy_ids)

    @api.depends('claim_ids')
    def _get_claim_count(self):
        """ Get policy count """
        self.claim_count = len(self.claim_ids)

    @api.depends('ticket_ids')
    def _get_ticket_count(self):
        """ Get policy count """
        self.ticket_count = len(self.ticket_ids)

    @api.depends('lead_ids')
    def _get_lead_count(self):
        """ Get lead count """
        self.lead_count = len(self.lead_ids)

    @api.depends('customer_ids')
    def _get_operator_count(self):
        """ Get customer count """
        self.customer_count = len(self.customer_ids)

    @api.depends('transaction_count')
    def _get_transaction_count(self):
        """ Get transaction details count """
        self.transaction_count = len(self.transaction_details)

    @api.depends('sale_count')
    def _get_sale_count(self):
        """ Get sale details count """
        self.sale_count = len(self.sale_details)

    @api.depends('purchase_count')
    def _get_purchase_count(self):
        """ Get purchase details count """
        self.purchase_count = len(self.purchase_details)

    @api.depends('account_count')
    def _get_account_count(self):
        """ Get account details count """
        self.account_count = len(self.account_details)

    @api.depends('opportunity_count')
    def _get_opportunity_count(self):
        """ Get account details count """
        self.opportunity_count = len(self.opportunity_ids)

    @api.depends('callreport_count')
    def _get_callreport_count(self):
        """ Get account details count """
        self.callreport_count = len(self.callreport_ids)

    def action_clear_search(self):
        """ clear search input """
        self.search_string = ""
        self.name = "Search"

    @api.model_create_multi
    def create(self, vals_list):
        """ Function for unlink first result and raise error if no string """
        res = super(MasterSearch, self).create(vals_list)
        search_index = self.env['master.search'].search_count(
            [('user_id', '=', self.env.user.id)])
        # unlink old search result if count greater than 10
        if search_index > 10:
            last_search = self.env['master.search'].search(
                [('id', '!=', res.id), ('user_id', '=', self.env.user.id)],
                order="create_date asc", limit=1)
            last_search.unlink() if last_search else False
        return res

    def action_search(self):
        """ search for the string and store search data """
        if self.search_string and "*" in self.search_string:
            return
        if not self.search_string:
            raise UserError(_("Please provide a search string!"))
        search_keys = self.search_string.split(" ")
        # delete all the lines
        # self.customer_ids = self.product_ids = self.transaction_details = False
        self.customer_ids = self.product_ids = self.sale_details = self.account_details = self.callreport_ids = False
        # search for entire sentence
        if self.match_entire:
            return self.search_query(self.search_string)
        # search for all the words
        for key in search_keys:
            search_vals = self.search_query(key)

        self.name = self.search_string

    def search_query(self, key):
        """ search for the model with given key and update result """
        company_id = self.env.company.id
        if self.search_mode == 'all':
            active_qry = """ 
            and obj.active in ({},{})
            """.format("'FALSE'", "'TRUE'")
        elif self.search_mode == 'active':
            active_qry = """ and obj.active in ({})""".format("'TRUE'")
        else:
            active_qry = """ and obj.active in ({})""".format("'FALSE'")

        #  search for customers
        self._search_customer(key, active_qry, company_id) \
            if self.search_by in ['any', 'customers'] else False
        # search for products
        self._search_products(key, active_qry, company_id) \
            if self.search_by in ['any', 'product'] else False
        # search for policies
        self._search_policies(key, active_qry, company_id) \
            if self.search_by in ['any', 'policy'] else False
        # search for claims
        self._search_claim(key, active_qry, company_id) \
            if self.search_by in ['any', 'claim'] else False
        self._search_ticket(key, active_qry, company_id) \
            if self.search_by in ['any', 'ticket'] else False
        self._search_opportunity(key, active_qry, company_id) \
            if self.search_by in ['any', 'opportunity details'] else False
        self._search_callreport(key, active_qry, company_id) \
            if self.search_by in ['any', 'call reports'] else False
        # # search for inventory transactions
        # self._search_inventory_transactions(key, active_qry, company_id) \
        #     if self.search_by in ['any', 'transaction details'] else False
        # search for inventory transactions
        self._search_sale_transactions(key, active_qry, company_id) \
            if self.search_by in ['any', 'sale details'] else False
        # # search for purchase transactions
        # self._search_purchase_transactions(key, active_qry, company_id) \
        #     if self.search_by in ['any', 'purchase details'] else False
        # search for account transactions
        self._search_account_transactions(key, active_qry, company_id) \
            if self.search_by in ['any', 'account details'] else False

    def _search_account_transactions(self, key, active_qry, company_id):
        """ Search for all account transactions """
        sp_query = """
        SELECT 
            am.id from account_move am
        LEFT JOIN 
            res_partner p on p.id = am.partner_id
        WHERE 
            am.company_id = {op_id}
                AND 
                 (am.name ILIKE '%{key}%'
                OR 
                 p.name ILIKE '%{key}%'
                OR 
                 am.state ILIKE '%{key}%')
        GROUP BY 
            am.id,p.name
        """
        self._cr.execute(
            sp_query.format(op_id=company_id, key=key, active=active_qry))
        moves = self._cr.dictfetchall()
        move_ids = self.env['account.move'].browse([i['id'] for i in moves])
        self.account_details += move_ids

    def _search_purchase_transactions(self, key, active_qry, company_id):
        """ Search for all purchase transactions """
        sp_query = """
        SELECT 
            po.id from purchase_order po
        LEFT JOIN 
            res_partner p on p.id = po.partner_id
        WHERE 
            po.company_id = {op_id}
                AND 
                 (po.name ILIKE '%{key}%'
                OR 
                 p.name ILIKE '%{key}%'
                OR 
                 po.state ILIKE '%{key}%')
        GROUP BY 
            po.id,p.name
        """
        self._cr.execute(
            sp_query.format(op_id=company_id, key=key, active=active_qry))
        purchases = self._cr.dictfetchall()
        purchase_ids = self.env['purchase.order'].browse(
            [i['id'] for i in purchases])
        self.purchase_details += purchase_ids

    def _search_sale_transactions(self, key, active_qry, company_id):
        """ Search for all sale transactions """
        sp_query = """
        SELECT 
            sl.id from sale_order sl
        LEFT JOIN 
            res_partner p on p.id = sl.partner_id
        LEFT JOIN 
            product_pricelist pl
                ON 
                 pl.id = sl.pricelist_id
        LEFT JOIN 
            account_payment_term pt
                ON 
                 pt.id = sl.payment_term_id
        WHERE 
            sl.company_id = {op_id}
                AND 
                 (sl.name ILIKE '%{key}%'
                OR 
                 p.name ILIKE '%{key}%'
                OR 
                 sl.state ILIKE '%{key}%'
                OR 
                 pl.name::text ILIKE '%{key}%')
        GROUP BY 
            sl.id,p.name,pl.name,pt.name
        """
        self._cr.execute(
            sp_query.format(op_id=company_id, key=key, active=active_qry))
        sales = self._cr.dictfetchall()
        sale_ids = self.env['sale.order'].browse([i['id'] for i in sales])
        self.sale_details += sale_ids



    # def _search_inventory_transactions(self, key, active_qry, company_id):
    #     """ Search for all inventory transactions """
    #     sp_query = """
    #     SELECT
    #         sp.id from stock_picking sp
    #     LEFT JOIN
    #         res_partner p on p.id = sp.partner_id
    #     LEFT JOIN
    #         stock_picking_type t
    #             ON
    #              t.id = sp.picking_type_id
    #     WHERE
    #         sp.company_id = {op_id}
    #             AND
    #              (sp.name ILIKE '%{key}%'
    #             OR
    #              p.name ILIKE '%{key}%'
    #             OR
    #              sp.state ILIKE '%{key}%'
    #             OR
    #              t.name::text ILIKE '%{key}%')
    #     GROUP BY
    #         sp.id,p.name,t.name
    #     """
    #     self._cr.execute(
    #         sp_query.format(op_id=company_id, key=key, active=active_qry))
    #     transactions = self._cr.dictfetchall()
    #     transaction_ids = self.env['stock.picking'].browse(
    #         [i['id'] for i in transactions])
    #     self.transaction_details += transaction_ids

    def _search_products(self, key, active_qry, company_id):
        """ search for products """
        pt_query = """
        SELECT 
            pt.id 
        FROM 
            product_template pt
        LEFT JOIN 
            product_category pc 
                ON 
                 pc.id = pt.categ_id
        WHERE 
            (pt.name::text ILIKE '%{key}%'
            OR 
             pt.default_code ILIKE '%{key}%'
            OR 
             pt.type ILIKE '%{key}%'
            OR 
             pt.description::text ILIKE '%{key}%'
            OR 
             pc.name ILIKE '%{key}%')
    """
        self._cr.execute(pt_query.format(op_id=company_id, key=key,
                                         active=active_qry).replace('obj',
                                                                    'pt'))
        template_ids = self._cr.dictfetchall()
        product_template_ids = self.env['product.template'].browse(
            [i['id'] for i in template_ids])
        self.product_ids += product_template_ids

    def _search_callreport(self, key, active_qry, company_id):
        """ search for products """
        pt_query = """
        SELECT 
            pt.id 
        FROM 
            call_report pt
        LEFT JOIN 
            res_partner pc 
                ON 
                 pc.id = pt.partner_id
        
        WHERE 
            (pt.name::text ILIKE '%{key}%'
            OR 
             pt.description ILIKE '%{key}%'
             OR 
             pt.outcome_of_visit::text ILIKE '%{key}%'
            OR 
             pt.visit_detail::text ILIKE '%{key}%'
            OR 
             pc.name::text ILIKE '%{key}%')

    """
        self._cr.execute(pt_query.format(op_id=company_id, key=key,
                                         active=active_qry).replace('obj',
                                                                    'pt'))
        insurance_callreport_ids = self._cr.dictfetchall()
        callreport_ids = self.env['call.report'].browse(
            [i['id'] for i in insurance_callreport_ids])
        self.callreport_ids += callreport_ids


    def _search_policies(self, key, active_qry, company_id):
        """ search for policies """
        pt_query = """
        SELECT 
            pt.id 
        FROM 
            insurance_policy pt
        LEFT JOIN 
            res_partner pc 
                ON 
                 pc.id = pt.partner_id
        
        WHERE 
            (pt.name::text ILIKE '%{key}%'
            OR 
             pt.note_field ILIKE '%{key}%'
            OR 
             pt.endorsement_comments::text ILIKE '%{key}%'
            OR 
             pc.name::text ILIKE '%{key}%')

    """
        self._cr.execute(pt_query.format(op_id=company_id, key=key,
                                         active=active_qry).replace('obj',
                                                                    'pt'))
        insurance_policy_ids = self._cr.dictfetchall()
        policy_ids = self.env['insurance.policy'].browse(
            [i['id'] for i in insurance_policy_ids])
        self.policy_ids += policy_ids

    def _search_claim(self, key, active_qry, company_id):
        """ search for claims """
        pt_query = """
        SELECT 
            pt.id 
        FROM 
            claim_details pt
        LEFT JOIN 
            res_partner pc 
                ON 
                 pc.id = pt.partner_id_store
       
        WHERE 
            (pt.name::text ILIKE '%{key}%'
            OR 
             pt.note_field ILIKE '%{key}%'
            OR 
             pt.incident_description ILIKE '%{key}%'
            OR 
             pt.description::text ILIKE '%{key}%'
             OR 
             pc.name::text ILIKE '%{key}%')

    """
        self._cr.execute(pt_query.format(op_id=company_id, key=key,
                                         active=active_qry).replace('obj',
                                                                    'pt'))
        insurance_claim_ids = self._cr.dictfetchall()
        claim_ids = self.env['claim.details'].browse(
            [i['id'] for i in insurance_claim_ids])
        self.claim_ids += claim_ids


    def _search_ticket(self, key, active_qry, company_id):
        """ search for tickets """
        pt_query = """
        SELECT 
            pt.id 
        FROM 
            help_ticket pt
        LEFT JOIN 
            res_partner pc 
                ON 
                 pc.id = pt.customer_id

        WHERE 
            (pt.name::text ILIKE '%{key}%'
            OR 
             pt.subject ILIKE '%{key}%'
            OR 
             pt.description::text ILIKE '%{key}%'
             OR 
             pc.name::text ILIKE '%{key}%')

    """
        self._cr.execute(pt_query.format(op_id=company_id, key=key,
                                         active=active_qry).replace('obj',
                                                                    'pt'))
        insurance_ticket_ids = self._cr.dictfetchall()
        ticket_ids = self.env['help.ticket'].browse(
            [i['id'] for i in insurance_ticket_ids])
        self.ticket_ids += ticket_ids

    def _search_opportunity(self, key, active_qry, company_id):
        """ search for leads """
        pt_query = """
        SELECT 
            pt.id 
        FROM 
            crm_lead pt
        LEFT JOIN 
            res_partner pc 
                ON 
                 pc.id = pt.partner_id

        WHERE 
            (pt.name::text ILIKE '%{key}%'
            OR 
             pc.name::text ILIKE '%{key}%')

    """
        self._cr.execute(pt_query.format(op_id=company_id, key=key,
                                         active=active_qry).replace('obj',
                                                                    'pt'))
        insurance_opportunity_ids = self._cr.dictfetchall()
        opportunity_ids = self.env['crm.lead'].browse(
            [i['id'] for i in insurance_opportunity_ids])
        self.opportunity_ids += opportunity_ids

    def _search_customer(self, key, active_qry, company_id):
        """ search for customer """
        query =""" 
        SELECT 
            r.id from res_partner r 
        WHERE 
            (r.parent_id is NULL ) 
                AND 
                 r.type = 'contact' {active}
                AND 
                r.non_employee != 'false'
                AND
                r.company_id = {op_id}
                AND 
                 (r.name ILIKE '%{key}%'
                OR 
                 r.street ILIKE '%{key}%'
                OR 
                 r.street2 ILIKE '%{key}%'
                OR 
                 r.city ILIKE '%{key}%'
                OR 
                 r.zip ILIKE '%{key}%'
                OR 
                 r.email ILIKE '%{key}%')
                 
        """
        query_params = query.format(op_id=company_id, key=key, active=active_qry).replace('obj',
                                                                        'r')
        self._cr.execute(query_params)
        customers = self._cr.dictfetchall()
        customer_ids = self.env['res.partner'].browse(
            [i['id'] for i in customers])
        self.customer_ids += customer_ids


    def action_navigate_record(self):
        return()
