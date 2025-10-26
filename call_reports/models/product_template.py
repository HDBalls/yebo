# -*- coding: utf-8 -*-
from odoo import api, fields, models
from .api_executor import RestAPI
from odoo.exceptions import UserError
from pprint import pprint


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    product_sub_type = fields.Many2one('product.sub.type', string='Product Sub Type', required=False)
    product_published = fields.Boolean(string='Published', default=False)
    product_linked = fields.Boolean(string='Linked', default=False)
    range_lines = fields.One2many('product.ranges', 'parent_product', string="Ranges")
    range_attribute = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'range_attribute')]", string='Range Attribute')
    range_attribute_name = fields.Char(related='range_attribute.name', string='Range Name')
    sub_attribute = fields.Char(string='Sub Attribute Name')
    api_external_name = fields.Many2one('product.api.names', string='External API Name')
    coverId = fields.Char(string='External API Id')
    insurercoverId = fields.Char(string='Insurer Internal Cover Id')
    maintain_one_purchase_unit = fields.Boolean('Maintain Singular Purchase')
    api_external_company_id = fields.Char(related='company_id.companyId', string='External Company API Id')
    api_external_range_validity = fields.Char(string='External Range Validity')
    terms = fields.Html(string='Terms')
    summary = fields.Text(string='Summary', required=False)
    form_view = fields.Char(string='Form View')
    quotation_template = fields.Char(string='Quotation Template')
    policy_template = fields.Char(string='Policy Template')
    requires_discharge_voucher = fields.Boolean('Requires Discharge Voucher')
    requires_underwriting = fields.Boolean('Requires Underwriting')
    discharge_voucher_template = fields.Char(string='Discharge Voucher Template')
    policy_comments = fields.Html(string='Comments')
    policy_clauses = fields.Html(string='Clauses')
    maximum_insureable_value = fields.Float('Maximum Insurable Value', default=0)
    sub_asset = fields.Boolean('Sub Asset', default=False)
    override_quote = fields.Boolean('Override Quotation Allowed?', default=False)
    instant_claim_payout = fields.Boolean('Instant Claim Payouts Allowed?', default=False)
    use_other_parameters = fields.Boolean('Use Other Parameters', help='This will allow other parameters to be used in the calculation eg for group life, use location stats etc.')
    num_instant_threshold = fields.Integer(string='Allowed # Instant Claims', default=0, store=True, help='This is the number of instant claims allowed per year on the same product.')
    amount_instant_threshold = fields.Float(string='Allowed Amount Instant Claims', default=0, store=True, help='This is the amount allowed for an instant claim.')
    minimum_policy_duration = fields.Integer('Minimum Policy Duration', default=1)
    minimum_policy_duration_type = fields.Selection(
        [('oneoff', 'One-Off'), ('days', 'Days'), ('weeks', 'Weeks'), ('months', 'Months'), ('year', 'Year')],
        default='year', string='Minimum Duration Type')
    payment_schedule = fields.Selection([('12', 'Month'), ('3', 'Quarter'), ('6', 'Half Year'), ('1', 'Year')],
                                        default='1', string='Cost Per')
    list_price_duration_type = fields.Selection(
        [('oneoff', 'One-Off'), ('days', 'Days'), ('weeks', 'Weeks'), ('months', 'Months'), ('year', 'Year')],
        default='year', string='List Price Duration')
    parent_child_type = fields.Selection(
        [('Parent', 'Parent'), ('Child', 'Child'), ('ParentChild', 'Parent Child')], string='Parent Child')
    child_sub_asset_type = fields.Selection(
        [('Family', 'Family'), ('Trip', 'Trip'), ('Content', 'Content'), ('GroupLife', 'GroupLife')], string='Child Sub Asset')
    sub_asset_type = fields.Selection(
        [('Family', 'Family'), ('Trip', 'Trip'), ('Content', 'Content'), ('GroupLife', 'GroupLife')], string='Sub Asset Usage')
    trip_type = fields.Many2one('lov.others.type', string='Travel Method', required=False,
                                domain="[('lov_type', '=', 'trip_type')]", help='Filters the different types of trip products (bus, rail etc)')
    trip_type_name = fields.Char(related='trip_type.name', string='Trip Mode')
    trip_type_local = fields.Selection([('local', 'Local'), ('intl', 'International')], default='intl',
                                       string='Trip Type')
    global_attribute = fields.Many2one('lov.others.type', string='Global Attribute', required=False,
                                domain="[('lov_type', '=', 'global_attribute')]")
    global_attribute_name = fields.Char(related='global_attribute.name', string='Global Attribute Name')
    trip_scope_destination = fields.Many2one('lov.others.type', string='Travel Destination',
                                             domain="[('lov_type', '=', 'trip_coverage_scope'), ('company_id', '=', company_id)]")
    trip_scope_destination_name = fields.Char(related='trip_scope_destination.name')
    trip_scope_class = fields.Many2one('lov.others.type', string='Plan Name',
                                       domain="[('many2one_id', '=', trip_scope_destination), ('lov_type', '=', 'trip_coverage_scope_child'), ('company_id', '=', company_id)]")
    trip_scope_sub_class = fields.Many2one('lov.others.type', string='Sub Plan Name',
                                           domain="[('many2one_id', '=', trip_scope_class), ('lov_type', '=', 'trip_coverage_scope_sub_child'), ('company_id', '=', company_id)]")
    trip_scope_class_name = fields.Char(related='trip_scope_class.name')
    trip_scope_sub_class_name = fields.Char(related='trip_scope_sub_class.name')

    gadget_sub_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'gadget_type')]", string='Gadget Type')
    quotation_percentage = fields.Float(string='Fixed Percentage')
    modelling_method = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'quotation_method')]", string='Quotation Method', help='FIXED: The cost of the insurance product is strictly based on the cost and is not changed by another factor.\n CALCULATED: The cost of the insurance product uses the just the product cost and the behaviour.\n LEARNING: The cost of the insurance product uses attributes of the product, geography and customer RFM plus satisfaction and claims propensity to get a weighted and balanced premium.\n PERCENTAGE: The cost of the insurance product is calculated as a fixed percentage of the asset(s) value.\n RANGE: The cost of the insurance product is calculated based on sliding ranges. This could be asset value or the attribute of the customer (like Age).')
    modelling_method_name = fields.Char(related='modelling_method.name')
    upper_premium_threshold = fields.Float('Upper Premium Threshold', store=True)
    lower_premium_threshold = fields.Float('Lower Premium Threshold', store=True)
    personal_weighting = fields.Float('Personal Weighting', store=True, digits=(16, 6))
    product_weighting = fields.Float('Product Weighting', store=True, default=1.0)
    average_premium_cost = fields.Float('Average Premium Cost', store=True)
    location_weighting = fields.Float('Geographical Weighting', store=True, digits=(16, 6))
    num_sales = fields.Integer('Number of Sales', store=True)
    num_claims = fields.Integer('Number of Claims', store=True)
    num_frauds = fields.Integer('Fraud Attempts', store=True)
    num_lost = fields.Integer(' - Lost', store=True)
    num_stolen = fields.Integer(' - Stolen', store=True)
    num_damaged = fields.Integer(' - Damaged', store=True)
    learning_product_weight_sales = fields.Float('Sales Weighting', default=0.3)
    learning_product_weight_fraud = fields.Float('Fraud Weighting', default=0.3)
    learning_product_weight_claims = fields.Float('Claims Weighting', default=0.4)
    learning_product_weight_claims_lost = fields.Float(' - Lost', default=0.4)
    learning_product_weight_claims_stolen = fields.Float(' - Stolen', default=0.3)
    learning_product_weight_claims_damaged = fields.Float(' - Damaged', default=0.3)
    standard_tariff_commission = fields.Float('Standard Tariff Commission')
    management_fee_commission = fields.Float('Management Fee')
    productId = fields.Char('productId')
    productName = fields.Char('productName')
    riskId = fields.Char('riskId')

    def action_publish_product(self):
        self.ensure_one()
        restapi = RestAPI()
        data_object = self.build_restapi_data()
        response = restapi.execute(data_object['URL'], type=data_object['METHOD'], data=data_object['data'])
        print("API RESPONSE ----> ", response.get('data'))
        if 'create_cover' in data_object['URL']:
            data = {"coverId": response.get('data').get('coverId')}
            self.write(data)
        else:
            data = {"companyId": response.get('data').get('companyId')}
            self.write(data)
        self.with_user(1).write({
            'product_published': True
        })

    def build_restapi_data(self) -> dict:
        return {"data": {"name": self.name, "description": self.description, "terms": self.terms},
                "URL": "/api/v1/create_cover",
                "METHOD": 'POST'
                }

    def action_add_cover_company(self):
        self.ensure_one()
        restapi = RestAPI()
        data_object = self.build_restapi_data()
        response = restapi.execute(data_object['URL'], type=data_object['METHOD'], data=data_object['data'])
        print("API RESPONSE ----> ", response)

        self.with_user(1).write({
            'product_linked': True
        })

    def build_restapi_data_cover(self) -> dict:
        return {"data": {"company_id": self.api_external_company_id, "cover_id": self.coverId, "unit_price": self.list_price, "range_validity": self.api_external_range_validity},
                "URL": "/api/v1/add_cover_to_company",
                "METHOD": 'POST'
                }

    def action_get_default_weights(self):
        self.write({
            'learning_product_weight_sales': self.company_id.learning_product_weight_sales,
            'learning_product_weight_fraud': self.company_id.learning_product_weight_fraud,
            'learning_product_weight_claims': self.company_id.learning_product_weight_claims,
            'learning_product_weight_claims_lost': self.company_id.learning_product_weight_claims_lost,
            'learning_product_weight_claims_stolen': self.company_id.learning_product_weight_claims_stolen,
            'learning_product_weight_claims_damaged': self.company_id.learning_product_weight_claims_damaged
        })


class ProductSubAssets(models.Model):
    _name = 'product.sub.assets'
    _description = 'Product Sub Assets'

    # SUB ASSET DETAILS
    description = fields.Html('Description')
    asset_value = fields.Float('Asset Value')
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    partner_id = fields.Many2one('res.partner', string='Customer')
    # product_id_sub_asset = fields.Many2one('product.product', string='Content', domain="[('sub_asset', '=', True), ('sub_asset_type', '=', 'Content')]") BALANTA
    product_id_sub_asset = fields.Many2one('product.template', string='Content',
                                           domain="[('sub_asset', '=', True), ('sub_asset_type', '=', 'Content')]")
    product_sub_asset_form = fields.Char(related='product_id_sub_asset.form_view')
    product_sub_asset_name = fields.Char(related='product_id_sub_asset.name')
    product_sub_asset_terms = fields.Html(related='product_id_sub_asset.terms')
    sub_asset = fields.Boolean(related='product_id_sub_asset.sub_asset')
    sub_asset_type = fields.Selection(related='product_id_sub_asset.sub_asset_type')
    quotation_id = fields.Many2one('sale.order', string='Quotation')
    company_id = fields.Many2one('res.company', string='Company', store=True)
    include_asset = fields.Boolean(string='Included')
    quote_retrieved = fields.Boolean(string='Quote Retrieved')
    premium = fields.Float('Premium')
    riders = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'riders')]",
                             string='Riders')
    riders_name = fields.Char(related='riders.name')
    riders_product = fields.Char(related='riders.char_filter')
    basic_salary = fields.Float('Basic Salary')
    member_job = fields.Many2one('occupation.names', string='Job Description')
    housing_component = fields.Float(' - Housing')
    transport_component = fields.Float('- Transport')
    unique_id = fields.Integer('Unique Id', store=True)
    comments = fields.Char('Comments')
    primary_member = fields.Boolean()

    # DEPENDANT DETAILS
    full_name = fields.Char('Full Name')
    date_of_birth = fields.Date('Date of Birth')
    c_relationship = fields.Many2one('lov.others.type', string='Relationship', required=False,
                                     domain="[('lov_type', '=', 'dependant_relationship')]")
    relationship_gender = fields.Selection([('male', 'Male'), ('female', 'Female')], string='Gender')
    processed = fields.Boolean('Processed', default=False)
    for_edit = fields.Boolean('For Edit', default=False)
    photo_field = fields.Binary('Photograph')
    street = fields.Char('Street')
    street2 = fields.Char('Street 2')
    email_address = fields.Char('Email')
    mobile = fields.Char('Mobile')
    lga_id = fields.Many2one('res.country.state.lga', 'LGA', store=True, domain="[('state_id', '=', state_id)]")
    state_id = fields.Many2one('res.country.state', store=True, domain="[('country_id', '=', 'Nigeria')]", string='State')
    attachment_ids = fields.Many2many('ir.attachment', 'insurance_group_rel', 'id', 'attachment_id', string="Add Attachments", help="Any attachments related to the asset.")

    def action_edit_member_attributes(self):
        # self.ensure_one()
        form_view = "call_reports.insurance_details_group_popup_form_inside_wizard"
        form_view_id = self.env.ref(form_view).id
        return {'name': 'Member Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'group.insurance.wizard',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'res_id': self.unique_id
                }

    def open_edit_popup_view(self):
        form_view = self.product_sub_asset_form
        if not form_view:
            raise UserError('Form not found. Contact Yebo Support.')
        else:
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'product.sub.assets',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': self.id
                    }

    def open_edit_popup_content_wizard_view(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Home Content Detail',
            'view_mode': 'form',
            'target': 'new',
            'res_model': 'content.insurance.wizard',
            'domain': [('sub_asset_id', '=', self.id)],
            'context': "{'default_sub_asset_id': active_id}",
        }

    def open_edit_popup_trip_wizard_view(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Trip Bundle Detail',
            'view_mode': 'form',
            'target': 'new',
            'res_model': 'trip.insurance.wizard',
            'domain': [('sub_asset_id', '=', self.id)],
            'context': "{'default_sub_asset_id': active_id}",
        }

    def action_edit_family_attributes(self):
        # self.ensure_one()
        form_view = "call_reports.insurance_details_family_popup_form_inside_wizard"
        form_view_id = self.env.ref(form_view).id
        return {'name': 'Family Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'family.insurance.wizard',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'res_id': self.unique_id
                }

    def action_add_dependant(self):
        dependent = self.env['res.partner']
        dependent.create({
            'parent_id': self.partner_id.id,
            'name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'c_relationship': self.c_relationship,
            'relationship_gender': self.relationship_gender,
            'dependant': True
            })
        self.write({
            'processed': True
        })

    def action_add_member(self):
        dependent = self.env['res.partner']
        dependent.create({
            'parent_id': self.partner_id.id,
            'name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'c_relationship': self.c_relationship,
            'relationship_gender': self.relationship_gender,
            'dependant': True,
            'image_1920': self.photo_field
            })
        self.write({
            'processed': True
        })


class ProductAPINames(models.Model):
    _name = 'product.api.names'
    _description = 'Product API Names'

    name = fields.Char(string='Name', required=True)


class ProductSubTypeNames(models.Model):
    _name = 'product.sub.type'
    _description = 'Product Sub Types'

    name = fields.Char(string='Name', required=True)

class ProductRanges(models.Model):
    _name = 'product.ranges'
    _description = 'Product Sub Ranges'

    name = fields.Char(string='Name')
    parent_product = fields.Many2one('product.template', string='Parent Product', required=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company.id, store=True)
    currency_id = fields.Many2one('res.currency', string='Currency', required=True, default=lambda self: self.env.user.company_id.currency_id.id)
    unique_character = fields.Char('Unique Character')
    trip_type_local = fields.Selection([('local', 'Local'), ('intl', 'International')], default='intl', string='Trip Type')
    trip_direction = fields.Many2one('lov.others.type', string='Termination', domain="[('lov_type', '=', 'trip_direction')]")
    trip_direction_name = fields.Char(related='trip_direction.name')
    trip_travellers = fields.Many2one('lov.others.type', string='Travellers', domain="[('lov_type', '=', 'trip_travellers')]")
    trip_travellers_name = fields.Char(related='trip_travellers.name')
    trip_scope_period = fields.Many2one('lov.others.type', string='Travel Length',
                                        domain="[('lov_type', '=', 'trip_coverage_period_scope'), ('company_id', '=', company_id)]")
    trip_scope_period_name = fields.Char(related='trip_scope_period.name')
    trip_scope_destination = fields.Many2one('lov.others.type', string='Travel Destination',
                                             domain="[('lov_type', '=', 'trip_coverage_scope'), ('company_id', '=', company_id)]")
    trip_scope_destination_name = fields.Char(related='trip_scope_destination.name')
    trip_scope_class = fields.Many2one('lov.others.type', string='Plan Name',
                                       domain="[('many2one_id', '=', trip_scope_destination), ('lov_type', '=', 'trip_coverage_scope_child'), ('company_id', '=', company_id)]")
    trip_scope_sub_class = fields.Many2one('lov.others.type', string='Sub Plan Name',
                                       domain="[('many2one_id', '=', trip_scope_class), ('lov_type', '=', 'trip_coverage_scope_sub_child'), ('company_id', '=', company_id)]")
    trip_scope_class_name = fields.Char(related='trip_scope_class.name')
    trip_scope_sub_class_name = fields.Char(related='trip_scope_sub_class.name')
    attribute_name = fields.Char(related='parent_product.range_attribute_name', string='Range Name')
    attribute = fields.Char(string='Attribute Name')
    sub_attribute = fields.Char(string='Sub Attribute Name')
    range_description = fields.Char('Range Description')
    surcharge_percentage = fields.Float(string='Surcharge Percentage')
    insurance_list_price = fields.Float(string='Cover Price')
    lower_integer_threshold = fields.Integer(string='Lower Integer')
    upper_integer_threshold = fields.Integer(string='Upper Integer')
    lower_float_value = fields.Float(string='Lower Float')
    upper_float_value = fields.Float(string='Upper Float')
    child_name = fields.Char('Child Name')








