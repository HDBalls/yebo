# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError
# from random import randint
# from odoo.osv import expression
# from odoo.tools import misc, safe_eval
import base64

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    asset_type = fields.Many2one('product.sub.type', string='Area', required=True)
    asset_type_name = fields.Char(related='asset_type.name')
    insurance_cost = fields.Monetary(string='Insurance Cost')
    product_sub_type = fields.Many2one('product.sub.type', string='Insurance Type', required=False)
    product_id_asset = fields.Many2one('product.template', string='Cover',
                                       domain="[('product_sub_type', '=', asset_type), ('company_id', '=', partner_company_id)]")
    requires_underwriting = fields.Boolean(related='product_id_asset.requires_underwriting')
    underwriting_complete = fields.Boolean('Underwriting Complete')
    primary_member = fields.Boolean()
    endorsement_comments = fields.Html('Endorsement Notes')

    sub_asset_ids = fields.One2many('product.sub.assets', 'quotation_id', string='Valuables')
    product_name = fields.Char(related='product_id_asset.name')
    use_other_parameters = fields.Boolean(related='product_id_asset.use_other_parameters')
    sub_attribute = fields.Char(string='Sub Attribute')
    quote_locked = fields.Boolean(string='Quote Locked')
    riders = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'riders')]", string='Riders')
    riders_name = fields.Char(related='riders.name')
    riders_product = fields.Char(related='riders.char_filter')
    parent_child_type = fields.Selection(related='product_id_asset.parent_child_type')
    range_attribute_name = fields.Char(related='product_id_asset.range_attribute_name')
    allow_override_quote = fields.Boolean(related='product_id_asset.override_quote')
    product_terms = fields.Html(related='product_id_asset.terms')
    product_modelling_method = fields.Char(related='product_id_asset.modelling_method_name')
    minimum_policy_duration = fields.Integer(related='product_id_asset.minimum_policy_duration')
    product_form_view = fields.Char(related='product_id_asset.form_view', store=True)
    form_view = fields.Char('Form View', store=True)
    always_reset_asset_value = fields.Boolean('Reset Asset Value')
    maintain_one_purchase_unit = fields.Boolean(related='product_id_asset.maintain_one_purchase_unit', store=True, string='Maintain Singular Purchase')
    cumulative_value = fields.Monetary(string="Cumulative Value", default=0, compute='compute_cumulative_rollup')
    # premium_value = fields.Monetary(string="Premium Value", default=0, compute='compute_cumulative_rollup_premium')
    asset_value = fields.Monetary(string="Asset Value")
    asset_value_stored = fields.Monetary(string="Stored Asset Value")
    rollup_value = fields.Float(string="Content Value", default=0, compute='compute_calculate_rollup')
    # rollup_premium = fields.Float(string="Premium Value", default=0, compute='compute_calculate_rollup_premium')
    asset_verified = fields.Boolean('Asset Verified?', default=False)
    asset_details_retrieved = fields.Boolean('Asset Retrieved?', default=False)
    quote_created = fields.Boolean('Quote Created?', default=False)
    policy_duration = fields.Integer('Policy Duration', default=1)
    duration_type = fields.Selection([('year', 'Year'), ('month', 'Month')], default='year')
    payment_schedule = fields.Selection([('12', 'Monthly'), ('3', 'Quarterly'), ('6', 'Half Yearly'), ('1', 'Yearly')], default='1')
    term_duration = fields.Selection([('5_Years', '5 Years'), ('10_Years', '10 Years'), ('15_Years', '15 Years'), ('20_Years', '20 Years')], default='10_Years')
    notes = fields.Text('Requestor Notes')
    record_source = fields.Char('Quote Source')
    line_separator = fields.Char(default='-')
    partner_company_id = fields.Many2one(related='partner_id.company_id')
    ins_employee_id = fields.Many2one('hr.employee', string='Salesperson',
                                      help='The internal user in charge of this contact.')
    auto_confirm_quotation = fields.Boolean(related='partner_company_id.auto_generate_so_from_quotations')
    auto_create_invoice = fields.Boolean(related='partner_company_id.auto_generate_invoice_from_so')
    auto_confirm_invoice = fields.Boolean(related='partner_company_id.auto_confirm_invoice')
    partner_state_id = fields.Many2one(related='partner_id.state_id')
    partner_is_company = fields.Boolean(related='partner_id.is_company')
    purchase_units = fields.Integer(string='Units', default=1)
    has_child_elements = fields.Integer(string='Has Child Elements')
    incoming_notes = fields.Text('Approver Notes')
    attachment_ids = fields.Many2many('ir.attachment', 'quote_documents_rel',
                                      'id', 'attachment_id', string="Add Attachments",
                                      help="Any attachments related to the asset.")
    discard_registration = fields.Boolean()

    # Fields specific to extras
    yes_image = fields.Binary(readonly=True)
    no_image = fields.Binary(readonly=True)
    report_file = fields.Integer('Report Id')
    quote_amount = fields.Monetary(string="Quote Amount", default=0)
    standard_quote_amount = fields.Monetary(string="Standard Quote Amount", default=0, store=True)
    discount_amount = fields.Monetary(string="Discount Amount", default=0, store=True)
    discount_percentage = fields.Float(string="Discount Proposed %age", default=0)
    ticket_number = fields.Char(string="Ticket Number")
    override_quote = fields.Boolean(string='Override Quote Amount?', store=True)
    approval_needed = fields.Boolean('Awaiting Approval?')
    awaiting_approval = fields.Boolean('Approval Needed?')
    approval_required = fields.Boolean(related='company_id.approval_on_quotations')
    approval_requested = fields.Boolean('Approval Requested')
    levels_of_approval = fields.Integer('Levels Needed', default=0)
    assets_retrieved = fields.Boolean('Assets Retrieved')

    # Fields specific to API
    external_quote_id = fields.Char('External Quotation Id')
    yebo_ai = fields.Integer(default=0)

    #   Fields specific to Vehicles
    vehicle_brand = fields.Many2one('car.vehicle.model.brand', string='Brand')
    vehicle_brand_id = fields.Integer(related='vehicle_brand.id', string='Brand')
    vehicle_brand_name = fields.Char(related='vehicle_brand.name', string='Brand Name')
    vehicle_model = fields.Many2one('car.vehicle.model', domain="[('car_brand_id', '=', vehicle_brand_id)]", string='Model')
    vehicle_model_name = fields.Char(related='vehicle_model.name', string='Model')
    vehicle_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_type')]",
                                   string='Vehicle Type')
    vehicle_type_name = fields.Char(related='vehicle_type.name')
    vehicle_usage = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_usage')]",
                                    string='Vehicle Usage')
    license_plate = fields.Char('License Plate', help='Vehicle license plate')
    vin_sn = fields.Char('VIN Number', store=True,
                         help='Unique number written on the vehicle motor (VIN number)')
    chassis_sn = fields.Char('Chassis Number', store=True,
                         help='Unique number written on the vehicle motor (SN number)')
    vehicle_retrieve = fields.Boolean(string='Retrieve Details')
    seats = fields.Integer('Number of Seats', help='Number of seats of the vehicle', store=True, readonly=False)
    vehicle_color = fields.Char('Vehicle Color', help='Colour of the vehicle', store=True, readonly=False)
    manufacture_year = fields.Char(string='Year of Manufacture')
    transmission = fields.Selection(
        [('manual', 'Manual'), ('automatic', 'Automatic')], string="Transmission", store=True, readonly=False)
    vehicle_check = fields.Selection(
        [('verified', 'Verified'), ('notfound', 'Not Found'), ('new', 'New')], string='.', default='new')

    #   Fields specific to Gadgets
    gadget_manufacturer = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'gadget_manufacturer')]",
                                   string='Gadget Manufacturer')
    gadget_manufacturer_name = fields.Char(related='gadget_manufacturer.name')
    gadget_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'gadget_type')]",
                                          string='Gadget Type')
    gadget_type_name = fields.Char(related='gadget_type.name')
    gadget_serial_number = fields.Char('Serial Number/IMEI',
                                       help='For a phone, this should be the IMEI number. For other gadgets, this should be the device serial number. You can get this by dialing *#06#',
                                       copy=False)
    gadget_check = fields.Boolean(string='Check Gadget')

    # Fields specific to Buildings
    building_type = fields.Selection(
        [('Building', 'Building'), ('Content', 'Content'), ('Building_Content', 'Building & Content')], default='Building_Content',
        string='Building Insurance Type')
    building_description = fields.Text(string='Description', placeholder='e.g. A duplex of standard construction consisting of 6 bedrooms including 2- bedroom Boys-Quarters, gates, fence, which is situated at No. 1 Goodman Street, Lagos, Nigeria')

    # Fields specific to Health Insurance
    available_hospitals = fields.Many2one('hospitals.lga', string='Primary Hospital', domain="[('state_id', '=', partner_state_id)]")

    # Fields specific to Trip
    lga_id = fields.Many2one('res.country.state.lga', store=True, domain="[('state_id', '=', state_id)]", string='LGA From')
    state_id = fields.Many2one('res.country.state', store=True, domain="[('country_id', '=', 'Nigeria')]", string='From')
    lga_id_to = fields.Many2one('res.country.state.lga', store=True, domain="[('state_id', '=', state_id_to)]", string='LGA To')
    state_id_to = fields.Many2one('res.country.state', store=True, domain="[('country_id', '=', 'Nigeria')]", string='To')
    flight_from = fields.Many2one('airport.names', string='Flight From')
    flight_to = fields.Many2one('airport.names', string='Flight To')
    flight_from_l = fields.Many2one('airport.names', string='Flight From')
    flight_to_l = fields.Many2one('airport.names', string='Flight To')
    start_port = fields.Many2one('seaport.names', string='Start Port', domain="[('local', '=', True)]")
    end_port = fields.Many2one('seaport.names', string='End Port', domain="[('local', '!=', True)]")
    airlines = fields.Many2one('airline.names', string='Airline', domain="[('local', '=', False)]")
    airlines_l = fields.Many2one('airline.names', string='Airline', domain="[('local', '!=', False)]")
    rail_from = fields.Many2one('lov.others.type', string='Train From', domain="[('lov_type', '=', 'rail_station')]")
    rail_to = fields.Many2one('lov.others.type', string='Train To', domain="[('lov_type', '=', 'rail_station')]")
    trip_direction = fields.Many2one('lov.others.type', string='Termination', domain="[('lov_type', '=', 'trip_direction')]")
    trip_direction_name = fields.Char(related='trip_direction.name')
    trip_travellers = fields.Many2one('lov.others.type', string='Travellers', domain="[('lov_type', '=', 'trip_travellers')]")
    trip_travellers_name = fields.Char(related='trip_travellers.name')
    bus_companies = fields.Many2one('lov.others.type', string='Transporter',
                                    domain="[('lov_type', '=', 'bus_companies')]")
    trip_type_local = fields.Selection(
        [('local', 'Local'), ('intl', 'International')], default='intl', string='Coverage')
    trip_start = fields.Datetime(string='Trip Start')
    trip_end = fields.Datetime(string='Trip End')
    trip_type = fields.Many2one('lov.others.type', string='Trip Type', required=False, domain="[('lov_type', '=', 'trip_type')]")
    trip_type_name = fields.Char(related='trip_type.name', string='Trip Mode')
    product_id_asset_trip = fields.Many2one('product.template', string='Cover', domain="[('product_sub_type', '=', asset_type), ('trip_type','=',trip_type), ('company_id', '=', partner_company_id)]")

    # CORNERSTONE
    trip_scope_period = fields.Many2one('lov.others.type', string='Travel Length', domain="[('lov_type', '=', 'trip_coverage_period_scope'), ('company_id', '=', partner_company_id), ('product_id', '=', product_id_asset)]")
    trip_scope_period_name = fields.Char(related='trip_scope_period.name', string='Period Name')
    trip_scope_destination = fields.Many2one('lov.others.type', string='Travel Destination', domain="[('lov_type', '=', 'trip_coverage_scope'), ('company_id', '=', partner_company_id)]")
    trip_scope_destination_name = fields.Char(related='trip_scope_destination.name')
    trip_scope_class = fields.Many2one('lov.others.type', string='Plan', domain="[('many2one_id', '=', trip_scope_destination), ('lov_type', '=', 'trip_coverage_scope_child'), ('company_id', '=', partner_company_id)]")
    trip_scope_class_name = fields.Char(related='trip_scope_class.name')
    trip_scope_sub_class = fields.Many2one('lov.others.type', string='Sub Plan Name', domain="[('lov_type', '=', 'trip_coverage_scope_sub_child'), ('company_id', '=', partner_company_id)]")
    trip_scope_sub_class_name = fields.Char(related='trip_scope_sub_class.name')
    unique_character = fields.Char('Unique Character')

    # UNDERWRITING CHECKLIST
    #           Individual
    kyc_form = fields.Boolean(string='KYC Form')
    proposal_form = fields.Boolean(string='Completed Proposal Form')
    means_of_identity = fields.Boolean(string='Means of Identity')
    utility_bill = fields.Boolean(string='Utility Bill')
    passport_photographs = fields.Boolean(string='Passport Photograph')
    medical_required = fields.Boolean(string='Medical Examination Required', store=True)
    medical_done = fields.Boolean(string='Medical Examination Completed')

    # Corporate
    members_schedule = fields.Boolean(string='Members Schedule')
    evidence_of_contribution = fields.Boolean(string='Evidence of Contribution')
    cert_of_incorporation = fields.Boolean(string='Certificate of Incorporation')
    offer_letter = fields.Boolean(string='Offer Letter')

    # NOOR TAKAFUL
    riders_in = fields.Char('In Rider')

    def action_save_record(self):
        for rec in self:
            rec.write({})

    def action_get_quote_details(self):
        ctx = self.env['sale.order']
        model = ctx.create({
            'asset_type': self.asset_type

        })

        return {
            'name': 'Quotation Details',
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order',
            'view_mode': 'form,tree',
            'view_type': 'form',
            'target': 'current',
            'res_id': model.id
        }

    def action_create_lead(self):
        for rec in self:
            lead = self.env['crm.lead']
            lead.create({
                'partner_id': rec.partner_id.id,
                'expected_revenue': rec.quote_amount,
                'name': str(self.partner_id.name) + str('s opportunity : ') + str(self.product_id_asset.name)
            })
            self.write({
                'opportunity_id': lead.id
            })

    def action_quote_confirm(self):
        for rec in self:
            if self.sub_asset_ids:
                dependent = self.env['res.partner']
                for sub_asset_id in self.sub_asset_ids:
                    if sub_asset_id.full_name and not sub_asset_id.processed and not sub_asset_id.primary_member:
                        dependent.create({
                            'parent_id': self.partner_id.id,
                            'name': sub_asset_id.full_name,
                            'date_of_birth': sub_asset_id.date_of_birth,
                            'c_relationship': sub_asset_id.c_relationship.id,
                            'relationship_gender': sub_asset_id.relationship_gender,
                            'dependant': True,
                            'image_1920': sub_asset_id.photo_field
                        })
                        sub_asset_id.write({
                            'processed': True
                        })
                        if not self.maintain_one_purchase_unit:
                            self.purchase_units = self.purchase_units + 1
            rec.write({
                'quote_amount': rec.quote_amount,
                'discount_amount': rec.quote_amount - (rec.quote_amount * (rec.discount_percentage / 100)),
                'levels_of_approval': 0
            })
        this_products_line = []
        rec_list = [0, 0, {'product_id': rec.product_id_asset.id,
                           'temp_price': rec.quote_amount,
                           'product_uom_qty': rec.purchase_units,
                           'line_asset_type': rec.asset_type,
                           'product_uom': 1,
                           'name': rec.product_id_asset.name}]
        this_products_line.append(rec_list)
        # print(str('REQUIRES UNDERWRITING: ') + str(rec.product_id_asset.requires_underwriting))
        print(str('PAYMENT SCHEDULE: ') + str(rec.payment_schedule))

        if rec.payment_schedule:
            if rec.payment_schedule == '12':
                payment_term = 'Monthly'
            elif rec.payment_schedule == '6':
                payment_term= 'Half Yearly'
            elif rec.payment_schedule == '3':
                payment_term = 'Quarterly'
            else:
                payment_term = 'Immediate Payment'
            payment_term_id = self.env['account.payment.term'].search([('name', '=', payment_term)], limit=1).id
            print('PAYMENT TERM ID : ', payment_term_id)

        so_id = self.env['sale.order'].search([('id', '=', rec.id)])
        so_id.write({
            'insurance_cost': rec.quote_amount,
            'quote_created': True,
            'payment_term_id': payment_term_id,
            'order_line': this_products_line
            })

        print('OVERRIDE QUOTE? ', self.override_quote)
        if self.override_quote:
            self.action_validate_levels()
            self.action_request_approval()

        if not rec.product_id_asset.requires_underwriting or rec.underwriting_complete:
            if self.auto_confirm_quotation and not self.approval_requested:
                self.action_confirm()
                if self.auto_create_invoice:
                    target_invoice = self._create_invoices()
                    if self.auto_confirm_invoice:
                        target_invoice.action_post()
        else:
            so_id.write({
                'quote_created': False
            })

    def action_quote_confirm_already_confirmed(self):
        for rec in self:
            if rec.underwriting_complete:
                if self.auto_confirm_quotation and not self.approval_requested:
                    self.action_confirm()
                    rec.write({
                        'already_confirmed': True,
                        'quote_created': True
                    })
                    if self.auto_create_invoice:
                        target_invoice = self._create_invoices()
                        if self.auto_confirm_invoice:
                            target_invoice.action_post()
                self.env['group.insurance.wizard'].search([('quotation_id', '=', self.id)]).unlink()

            else:
                rec.write({
                    'quote_created': False
                })

    def action_get_vehicle_details(self):
        raise UserError('Integration not yet available')

    def action_validate_levels(self):
        for rec in self:

            levels_of_approval = 99
            approval_setting = self.env['approval.matrix'].search(
                [('approval_type', '=', 'Quotation'), ('product_id', '=', rec.product_id_asset.id),
                 ('company_id', '=', rec.partner_company_id.id)], limit=1)
            print('ENTERED the validation phase')
            print(rec.discount_percentage)

            if not approval_setting:
                raise UserError('No approval route found. Contact Support.')
            else:
                if approval_setting.trigger_amount_2 > 0:
                    print('ENTERED L122')
                    if rec.discount_percentage > approval_setting.trigger_amount_2:
                        print('ENTERED L1ww')
                        levels_of_approval = 3
                        rec.write({
                            'standard_quote_amount': rec.quote_amount,
                            'levels_of_approval': levels_of_approval
                        })
                    elif approval_setting.trigger_amount_1 < rec.discount_percentage < approval_setting.trigger_amount_2:
                        print('ENTERED L1')
                        levels_of_approval = 2
                        rec.write({
                            'standard_quote_amount': rec.quote_amount,
                            'levels_of_approval': levels_of_approval
                        })
                    elif approval_setting.trigger_amount_0 < rec.discount_percentage < approval_setting.trigger_amount_1:
                        print('ENTERED L2')
                        levels_of_approval = 1
                        rec.write({
                            'standard_quote_amount': rec.quote_amount,
                            'levels_of_approval': levels_of_approval
                        })

                if approval_setting.trigger_amount_1 > 0 and levels_of_approval == 99:
                    if approval_setting.trigger_amount_1 < rec.discount_percentage < approval_setting.trigger_amount_2:
                        print('ENTERED Lqqq1')
                        levels_of_approval = 2
                        rec.write({
                            'standard_quote_amount': rec.quote_amount,
                            'levels_of_approval': levels_of_approval
                        })
                    elif approval_setting.trigger_amount_0 < rec.discount_percentage < approval_setting.trigger_amount_1:
                        print('ENTERED L3')
                        levels_of_approval = 1
                        rec.write({
                            'standard_quote_amount': rec.quote_amount,
                            'levels_of_approval': levels_of_approval
                        })
                print(approval_setting.trigger_amount_2)
                print(approval_setting.trigger_amount_1)
                print(levels_of_approval)
                print(rec.levels_of_approval)
                if levels_of_approval == 99:
                # if approval_setting.trigger_amount_1 > 0 and levels_of_approval == 99:
                    print('ENTRY IF 1')
                    if rec.discount_percentage > approval_setting.trigger_amount_0:
                        print('ENTRY IF 2')
                        print('ENTERED L4')
                        levels_of_approval = 1
                        rec.write({
                            'standard_quote_amount': rec.quote_amount,
                            'levels_of_approval': levels_of_approval
                        })

                else:
                    print('ENTERED wwwwL1')
                    rec.write({
                        'standard_quote_amount': rec.quote_amount,
                        'levels_of_approval': levels_of_approval
                    })

    def action_request_approval(self):
        self.write({
            'approval_requested': True
        })
        notes = 'REQUEST JUSTIFICATION:' + '\r\n' + '\r\n' + str(self.notes)
        approval_record = self.env['transient.approvals'].create(
            {
                'company_id': self.company_id.id,
                'partner_id': self.partner_id.id,
                'approval_item_id': self._origin.id,
                'product_id': self.product_id_asset.id,
                'ins_employee_id': self.ins_employee_id.id,
                'so_id': self._origin.id,
                'approval_type': 'Quotation',
                'approval_group_type': 'Quotations',
                'comments': str('Cover: ') + (str(self.asset_type_name)).upper() + '\r\n' + str('Product: ') + (str(self.product_id_asset.name)).upper() + '\r\n' + str('Initial quote: ₦') + str(self.standard_quote_amount) + '\r\n' + str('Discount Requested: ') + str(self.discount_percentage) + str('%'),
                'notes': self.notes,
                'requested_discount': self.discount_percentage,
                'approval_status': 'Pending'
            })
        approval_record.message_post(body=notes)

        users = self.env.ref('call_reports.group_quotation_approver').users
        for user in users:
            if user.company_id == self.company_id:
                self.activity_schedule('call_reports.ins_alert_discount_approval', user_id=user.id,
                                       note=f'Discount Awaiting Approval {self.name}',
                                       summary='Discount awaiting approval.')
            # stage = self.env['claim.stage'].search([('name', '=', 'Awaiting Approval')], limit=1).id
            # self.write({
            #     'next_step': 'awaiting_approval',
            #     'stage_id': stage
            # })
        search_product_approval = self.env['approval.matrix'].search([('product_id', '=', self.product_id_asset.id), ('approval_type', '=', 'Quotation')], limit=1)
        if search_product_approval:
            admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Approvals')], limit=1).id
            approver_id = search_product_approval.approver_1_id.id
            self.env['universal.inbox'].create({
                'res_id': approval_record._origin.id,
                'model': 'Approvals',
                'inbox_admin_id': admin_id,
                'sub_status': 'Awaiting Approval',
                'status': 'Assigned',
                'approval_type': 'Quotation',
                'description': (str(self.product_id_asset.name)).upper() + str(' Initial quote: ₦') + str(self.standard_quote_amount) + str(' Discount Requested: ') + str(self.discount_percentage) + str('%'),
                'company_id': self.company_id.id,
                'employee_id': approver_id
            })
        # message = 'The discount request has been sent for approval.'
        # self.call_rainbow_man(message)
        return {
            'effect': {
                'fadeout': 'slow',
                'message': 'The discount request has been sent for approval.',
                'type': 'rainbow_man',
            }
        }

    def call_rainbow_man(self, message):
        return {
            'effect': {
                'fadeout': 'slow',
                'message': message,
                'type': 'rainbow_man',
            }
        }

    def action_main_get_quote_calculator(self):
        try:
            if self.always_reset_asset_value:
                self.write({
                    'asset_value': 0
                })
            self.write({
                'asset_value_stored': self.rollup_value + self.asset_value
            })

            if self.payment_schedule:
                if self.payment_schedule == '12':
                    payment_term = 'Monthly'
                elif self.payment_schedule == '6':
                    payment_term = 'Half Yearly'
                elif self.payment_schedule == '3':
                    payment_term = 'Quarterly'
                else:
                    payment_term = 'Immediate Payment'
                payment_term_id = self.env['account.payment.term'].search([('name', '=', payment_term)], limit=1).id

            if self.rollup_value > 0:
                self.write({
                    'asset_value': self.rollup_value + self.asset_value
                })
            price = 0.0
            if self.product_id_asset.modelling_method_name == 'Fixed':
                price = self.product_id_asset.list_price
                units = self.purchase_units
                if not self.payment_schedule:
                    self.write({
                        'payment_schedule': '1'
                    })
                self.write({
                    'payment_term_id': payment_term_id
                })
                payment_schedule = self.payment_schedule
                proposed_cost = (self.product_id_asset.list_price * units * self.policy_duration * int(self.product_id_asset.payment_schedule))

                # print('LIST PRICE : ', self.product_id_asset.list_price)
                # print('UNITS: ', units)
                # print('POLICY DURATION: ', self.policy_duration)
                # print('COST PER: ', int(self.product_id_asset.payment_schedule))

                self.write({
                    'quote_amount': proposed_cost,
                    'asset_details_retrieved': True,
                    'asset_value_stored': self.asset_value_stored * units
                })
                product_id_sub_assets = self.env['product.sub.assets'].search([('quotation_id', '=', self.id)])
                for product_id_sub_asset in product_id_sub_assets:
                    product_id_sub_asset.write({
                        'quote_retrieved': True
                    })

            if self.product_id_asset.modelling_method_name == 'Range':
                if self.record_source != 'yeboai':
                    unique_character = str(self.trip_direction_name) + str(self.trip_travellers_name) + str(
                        self.trip_scope_period_name) + str(self.trip_scope_destination_name) + str(
                        self.trip_scope_class_name) + str(self.trip_scope_sub_class_name)
                    if self.product_id_asset.sub_attribute:
                        # CONVERT THE LOV IDS FOR ALL NON-YEBO.ai QUOTES
                        if self.asset_type_name == 'Vehicle':
                            sub_attribute = self.vehicle_type_name
                else:
                    unique_character = self.unique_character

                units = self.purchase_units
                fixed_cost = self.product_id_asset.list_price
                if self.range_attribute_name == 'Contact Exclusions':
                    age = self.partner_id.age
                    if age:
                        get_sub_ranges = self.env['product.ranges'].search([('parent_product', '=', self.product_id_asset.id)])
                        for get_sub_range in get_sub_ranges:
                            if get_sub_range.lower_age_threshold <= age <= get_sub_range.upper_age_threshold:
                                proposed_cost = get_sub_range.insurance_list_price
                                if proposed_cost > 0:
                                    proposed_cost = proposed_cost + fixed_cost
                                    self.write({
                                        'quote_amount': proposed_cost * units,
                                        'asset_details_retrieved': True,
                                        'asset_value_stored': self.asset_value_stored * units
                                    })
                                else:
                                    raise UserError('A suitable price meeting the criteria was not found.')
                if self.range_attribute_name == 'Asset Value':
                    asset_value = self.asset_value
                    if asset_value:
                        get_sub_ranges = self.env['product.ranges'].search([('parent_product', '=', self.product_id_asset.id)])
                        for get_sub_range in get_sub_ranges:
                            if get_sub_range.lower_float_value <= asset_value <= get_sub_range.upper_float_value:
                                proposed_cost = get_sub_range.insurance_list_price
                                proposed_cost = proposed_cost + fixed_cost
                                if proposed_cost > 0:
                                    self.write({
                                        'quote_amount': proposed_cost * units,
                                        'asset_details_retrieved': True,
                                        'asset_value': asset_value,
                                        'asset_value_stored': self.asset_value_stored * units
                                    })
                                else:
                                    raise UserError('A suitable price meeting the criteria was not found.')

                if self.range_attribute_name == 'Fixed Value':
                    sub_attribute = self.sub_attribute
                    asset_value = self.asset_value
                    proposed_cost = 0
                    if not self.product_id_asset.sub_attribute:
                        get_sub_ranges = self.env['product.ranges'].search([('parent_product', '=', self.product_id_asset.id)])
                        for get_sub_range in get_sub_ranges:
                            # print(str('COMPARE VALUE: ') + str(get_sub_range.lower_float_value))
                            if not self.product_id_asset.sub_attribute:
                                if get_sub_range.lower_float_value == asset_value:
                                    proposed_cost = get_sub_range.insurance_list_price
                                    # print(str('PROPOSED COST: ') + str(proposed_cost))
                                    proposed_cost = proposed_cost + fixed_cost
                                    if proposed_cost > 0:
                                        # print(str('FOUND VALUE: ') + str(get_sub_range.name))
                                        self.write({
                                            'quote_amount': proposed_cost * units,
                                            'asset_details_retrieved': True,
                                            'asset_value_stored': self.asset_value_stored * units
                                        })
                                    else:
                                        raise UserError('A suitable price meeting the criteria was not found.')
                    else:
                        get_sub_ranges = self.env['product.ranges'].search([('parent_product', '=', self.product_id_asset.id)])
                        if self.product_id_asset.sub_attribute == 'Vehicle':
                            sub_attribute = self.vehicle_type_name
                        for get_sub_range in get_sub_ranges:
                            # print(str('STATIC SUBATTRIBUTE: ') + str(sub_attribute))
                            # print(str('FLOATING SUBATTRIBUTE: ') + str(get_sub_range.sub_attribute))
                            if get_sub_range.sub_attribute == sub_attribute:
                                proposed_cost = get_sub_range.insurance_list_price
                                # print(str('PROPOSED COST: ') + str(proposed_cost))
                                proposed_cost = proposed_cost + fixed_cost
                                if proposed_cost > 0:
                                    self.write({
                                        'quote_amount': proposed_cost * units,
                                        'asset_details_retrieved': True,
                                        'asset_value_stored': self.asset_value_stored * units
                                    })

                    if proposed_cost == 0:
                        raise UserError('A suitable price meeting the criteria was not found.')

                if self.range_attribute_name == 'Static Variants':
                    if not self.product_id_asset.global_attribute:
                        asset_value = self.asset_value
                        get_sub_range = self.env['product.ranges'].search([('parent_product', '=', self.product_id_asset.id), ('unique_character', '=', unique_character)], limit=1)
                        proposed_cost = get_sub_range.insurance_list_price
                        proposed_cost = proposed_cost + fixed_cost
                        if proposed_cost > 0:
                            self.write({
                                'quote_amount': proposed_cost * units,
                                'asset_details_retrieved': True,
                                'asset_value': asset_value,
                                'asset_value_stored': self.asset_value_stored * units
                            })
                        else:
                            raise UserError('A suitable price meeting the criteria was not found.')
                    if self.product_id_asset.global_attribute:
                        if self.product_id_asset.global_attribute_name == 'Age':
                            age = self.partner_id.age
                        if age:
                            get_sub_age_range_global = self.env['product.template'].search([('default_code', '=', 'GLOBAL'), ('company_id', '=', self.partner_company_id.id)])
                            if get_sub_age_range_global:
                                get_sub_age_ranges = self.env['product.ranges'].search([('sub_attribute', '=', 'Age'), ('parent_product', '=', get_sub_age_range_global.id), ('company_id', '=', self.partner_company_id.id)])
                                for get_sub_age_range in get_sub_age_ranges:
                                    if get_sub_age_range.lower_integer_threshold <= age <= get_sub_age_range.upper_integer_threshold:
                                        surcharge = get_sub_age_range.surcharge_percentage
                                        get_sub_range = self.env['product.ranges'].search(
                                            [('parent_product', '=', self.product_id_asset.id),
                                             ('unique_character', '=', unique_character)], limit=1)
                                        proposed_cost = get_sub_range.insurance_list_price
                                        proposed_cost = proposed_cost + (proposed_cost * (surcharge / 100))
                                        if proposed_cost > 0:
                                            self.write({
                                                'quote_amount': proposed_cost * units,
                                                'asset_details_retrieved': True,
                                                'asset_value': asset_value,
                                                'asset_value_stored': self.asset_value_stored * units
                                            })
                                        else:
                                            raise UserError('A suitable price meeting the criteria was not found.')
                                    else:
                                        raise UserError('A suitable price meeting the criteria was not found.')
                        else:
                            raise UserError('The customers age must be supplied.')

            if self.product_id_asset.modelling_method_name == 'Percentage':
                if self.record_source != 'yeboai':
                    # CONVERT THE LOV IDS FOR ALL NON-YEBO.ai QUOTES
                    if self.riders:
                        riders_name = self.riders_name
                    else:
                        riders_name = self.riders_in

                price = self.product_id_asset.list_price
                proposed_cost = self.asset_value * (self.product_id_asset.quotation_percentage / 100)
                units = self.purchase_units
                asset_value = self.asset_value

                if self.product_id_asset.range_lines:
                    get_sub_range = self.env['product.ranges'].search([('parent_product', '=', self.product_id_asset.id), ('company_id', '=', self.partner_company_id.id), ('child_name', '=', riders_name)], limit=1)
                    if get_sub_range:
                        proposed_cost = proposed_cost + ((get_sub_range.surcharge_percentage / 100) * self.asset_value)
                        # print(str('CHILD PERCENTAGE: ') + str(get_sub_range.surcharge_percentage))
                self.write({
                    'quote_amount': proposed_cost * units,
                    'asset_details_retrieved': True,
                    'asset_value_stored': self.asset_value_stored * units
                })

                product_id_sub_assets = self.env['product.sub.assets'].search([('quotation_id', '=', self.id)])
                for product_id_sub_asset in product_id_sub_assets:
                    product_id_sub_asset.write({
                        'quote_retrieved': True
                    })
            if self.product_id_asset.modelling_method_name == 'Learning' or self.product_id_asset.modelling_method_name == 'Calculated':
                if self.asset_value < 1:
                    raise UserError('The asset value must be more than ₦0.00')
                upt = self.product_id_asset.upper_premium_threshold
                lpt = self.product_id_asset.lower_premium_threshold
                if lpt > 0:
                    if not self.partner_id.is_company:
                        # GET CORPORATE WEIGHTINGS FOR INDIVIDUALS
                        individual_recency_factor_weighting = self.partner_company_id.individual_recency_factor_weighting
                        individual_satisfaction_factor_weighting = self.partner_company_id.individual_satisfaction_factor_weighting
                        individual_frequency_factor_weighting = self.partner_company_id.individual_frequency_factor_weighting
                        individual_monetary_factor_weighting = self.partner_company_id.individual_monetary_factor_weighting
                        individual_claims_factor_weighting = self.partner_company_id.individual_claims_factor_weighting

                        # GET INDIVIDUAL VALUES
                        recency_factor = self.partner_id.recency_factor
                        frequency_factor = self.partner_id.frequency_factor
                        monetary_factor = self.partner_id.monetary_factor
                        claims_factor = self.partner_id.claims_factor
                        satisfaction_factor = self.partner_id.satisfaction_factor

                        # CALCULATE THE WEIGHTING FOR THE SALE
                        recency = individual_recency_factor_weighting * recency_factor
                        satisfaction = individual_satisfaction_factor_weighting * satisfaction_factor
                        frequency = individual_frequency_factor_weighting * frequency_factor
                        monetary = individual_monetary_factor_weighting * monetary_factor
                        claims = individual_claims_factor_weighting * claims_factor
                        average_factor = (recency + satisfaction + frequency + monetary + claims)

                        # CRUNCH THE QUOTATION NUMBERS
                        discount_spread_points = (upt - lpt) * 10
                        weighted_spread_points = (discount_spread_points * 0.1 * (average_factor / 10)) * 100
                        proposed_discount = (lpt * 100) + weighted_spread_points
                        proposed_cost = self.asset_value * (proposed_discount / 100)
                        # print(proposed_cost)

                        # ABOVE CALCULATION USED FOR BOTH LEARNING AND CALCULATED
                        if self.product_id_asset.modelling_method == 'Learning':
                            # PRODUCT CALCULATION
                            learning_product_weight_fraud = self.product_id_asset.learning_product_weight_fraud
                            learning_product_weight_claims = self.product_id_asset.learning_product_weight_claims
                            learning_product_weight_claims_lost = self.product_id_asset.learning_product_weight_claims_lost
                            learning_product_weight_claims_stolen = self.product_id_asset.learning_product_weight_claims_stolen
                            learning_product_weight_claims_damaged = self.product_id_asset.learning_product_weight_claims_damaged

                            num_sales = self.product_id_asset.num_sales
                            num_claims = self.product_id_asset.num_claims
                            num_frauds = self.product_id_asset.num_frauds
                            num_lost = self.product_id_asset.num_lost
                            num_stolen = self.product_id_asset.num_stolen
                            num_damaged = self.product_id_asset.num_damaged
                            weighted_claims_lost = (num_lost / num_claims) * learning_product_weight_claims_lost
                            weighted_claims_stolen = (num_stolen / num_claims) * learning_product_weight_claims_stolen
                            weighted_claims_damaged = (num_damaged / num_claims) * learning_product_weight_claims_damaged
                            weighted_claims_total_p = (weighted_claims_lost + weighted_claims_stolen + weighted_claims_damaged) * 10

                            # LOCATION CALCULATION
                            learning_location_weight_fraud = self.partner_id.lga_id.learning_location_weight_fraud
                            learning_location_weight_claims = self.partner_id.lga_id.learning_location_weight_claims
                            learning_location_weight_claims_lost = self.partner_id.lga_id.learning_location_weight_claims_lost
                            learning_location_weight_claims_stolen = self.partner_id.lga_id.learning_location_weight_claims_stolen
                            learning_location_weight_claims_damaged = self.partner_id.lga_id.learning_location_weight_claims_damaged

                            num_sales = self.partner_id.lga_id.num_sales
                            num_claims = self.partner_id.lga_id.num_claims
                            num_frauds = self.partner_id.lga_id.num_frauds
                            num_lost = self.partner_id.lga_id.num_lost
                            num_stolen = self.partner_id.lga_id.num_stolen
                            num_damaged = self.partner_id.lga_id.num_damaged
                            weighted_claims_lost = (num_lost / num_claims) * learning_location_weight_claims_lost
                            weighted_claims_stolen = (num_stolen / num_claims) * learning_location_weight_claims_stolen
                            weighted_claims_damaged = (num_damaged / num_claims) * learning_location_weight_claims_damaged
                            weighted_claims_total_l = (
                                        weighted_claims_lost + weighted_claims_stolen + weighted_claims_damaged) * 10

                            # CALCULATE ALL 3 WEIGHTS (PRODUCT, CUSTOMER, LOCATION)
                            cumulative_factor = (average_factor + weighted_claims_total_p + weighted_claims_total_l) / 3
                            weighted_spread_points = (discount_spread_points * 0.1 * (cumulative_factor / 10)) * 100
                            proposed_discount = (lpt * 100) + weighted_spread_points
                            proposed_cost = self.asset_value * (proposed_discount / 100)

                            # print(proposed_cost)
                    self.write({
                        'quote_amount': proposed_cost,
                        'asset_details_retrieved': True
                    })
                    # REMOVED the SETTING OF ASSET VALUE to ZERO FROM ABOVE WRITE STATEMENT
                    product_id_sub_assets = self.env['product.sub.assets'].search([('quotation_id', '=', self.id)])
                    for product_id_sub_asset in product_id_sub_assets:
                        product_id_sub_asset.write({
                            'quote_retrieved': True
                        })
            self.register_asset_to_partner()

            if self.record_source != 'yeboai':
                # print('OUTER')
                form_view = self.product_form_view
                if not form_view:
                    raise UserError('Form not found. Contact Yebo Support.')
                else:
                    # print(form_view)
                    form_view_id = self.env.ref(form_view).id
                return {'name': 'Policy Details',
                        'type': 'ir.actions.act_window',
                        'view_type': 'form',
                        'res_model': 'sale.order',
                        'view_mode': 'form',
                        'view_id': form_view_id,
                        'target': 'new',
                        'res_id': self.id
                        }

        except Exception as e:
            error_model = self.env['exception.handling']
            log = error_model.create({
                'model': self._description,
                'employee_name': self.env.user.name,
                'record_name': self.name,
                'error_message': str(e)
            })
            # raise UserError('An error occurred while creating the policy.')
            return {'status': False, 'message': "An error occurred while getting the quote.", "error": str(e)}

        # return super

    def action_open_main_so_window(self):
        form_view = 'sale.view_order_form'
        if not form_view:
            raise UserError('Form not found. Contact Yebo Support.')
        else:
            form_view_id = self.env.ref(form_view).id
        return {'name': 'Policy Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'sale.order',
                'view_mode': 'form',
                'view_id': form_view_id,
                # 'target': 'new',
                'res_id': self.id
                }

    def action_get_policy_attributes(self):
        if self.asset_type_name == 'Trip':
            self.write({
                'product_id_asset': self.product_id_asset_trip,
                'trip_type_local': self.product_id_asset.trip_type_local
            })

        form_view = self.product_form_view

        if not form_view:
            raise UserError('Form not found. Contact Yebo Support.')
        else:
            form_view_id = self.env.ref(form_view).id
            if self.product_id_asset.child_sub_asset_type:
                if not self.assets_retrieved:
                    product_id_subassets = self.env['product.template'].search(
                    [('sub_asset_type', '=', self.product_id_asset.child_sub_asset_type), ('company_id', '=', self.partner_company_id.id)])

                    for product_id_subasset in product_id_subassets:
                        creator = self.sub_asset_ids.with_user(1).create({
                            'product_id_sub_asset': product_id_subasset.id,
                            'quotation_id': self.id,
                            'asset_value': product_id_subasset.list_price,
                            'include_asset': True
                                                })

                    if self.trip_type_name != 'Car':
                        product_id_subasset_car = self.env['product.sub.assets'].search(
                            [('quotation_id', '=', self.id), ('product_sub_asset_name', '=', 'Trip Vehicle')])
                        product_id_subasset_car.with_user(1).unlink()

                    self.assets_retrieved = True

            if self.record_source != 'yeboai':
                return {'name': 'Policy Details',
                        'type': 'ir.actions.act_window',
                        'view_type': 'form',
                        'res_model': 'sale.order',
                        'view_mode': 'form',
                        'view_id': form_view_id,
                        'target': 'new',
                        'res_id': self.id
                        }

    def action_add_dependant_attributes(self):
        if not self.primary_member:
            no_name = self.env['product.sub.assets'].search([('quotation_id', '=', self.id), ('full_name', '=', False)])
            no_name.unlink()
            primary_id = self.env['lov.others.type'].search(
                [('lov_type', '=', 'dependant_relationship'), ('name', '=', 'Primary Family Member')]).id
            self.env['product.sub.assets'].with_user(1).create({
                'primary_member': True,
                'quotation_id': self.id,
                'c_relationship': primary_id,
                'full_name': self.partner_id.name,
                'date_of_birth': self.partner_id.date_of_birth,
                'relationship_gender': self.partner_id.relationship_gender,
                'product_id_sub_asset': self.product_id_asset.id,
                'include_asset': True
            })
            self.write({
                'primary_member': True
            })

        form_view = "call_reports.insurance_details_family_popup_form_inside_wizard"
        form_view_id = self.env.ref(form_view).id
        return {'name': 'Dependant Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'family.insurance.wizard',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'domain': [('quotation_id', '=', self.id)],
                'context': "{'default_quotation_id': active_id}",
                }

    def action_add_member_attributes(self):
        self.write({
            'always_reset_asset_value': True,
            'maintain_one_purchase_unit': True
        })
        form_view = "call_reports.insurance_details_group_popup_form_inside_wizard"
        form_view_id = self.env.ref(form_view).id
        return {'name': 'Member Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                # 'res_model': 'product.sub.assets',
                'res_model': 'group.insurance.wizard',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'domain': [('quotation_id', '=', self.id)],
                'context': "{'default_quotation_id': active_id}",
                }

    def action_import_members(self):
        form_view = "call_reports.noortakaful_import_product_sub_assets_wizard"
        form_view_id = self.env.ref(form_view).id
        # form_view = "call_reports.view_product_assets_import_tree"
        # form_view_id = self.env.ref(form_view).id
        return {'name': 'Import Member Details',
                'type': 'ir.actions.act_window',
                'view_type': 'tree',
                # 'res_model': 'product.sub.assets',
                'res_model': 'group.insurance.wizard',
                'view_mode': 'tree',
                'view_id': form_view_id,
                'target': 'new',
                # 'quotation_id': self.id,
                'res_id': self.id
                }

    @api.depends('sub_asset_ids.asset_value', 'sub_asset_ids.include_asset')
    def compute_calculate_rollup(self):
        for record in self:
            rollup_value = 0
            for sub_asset_id in record.sub_asset_ids:
                if sub_asset_id.include_asset:
                    rollup_value += sub_asset_id.asset_value
            record.rollup_value = rollup_value

    @api.depends('rollup_value', 'asset_value')
    def compute_cumulative_rollup(self):
        for record in self:
            record.write({
                'cumulative_value': record.rollup_value + record.asset_value
            })

    # @api.depends('sub_asset_ids.premium', 'sub_asset_ids.include_asset')
    # def compute_calculate_rollup_premium(self):
    #     for record in self:
    #         rollup_premium = 0
    #         for sub_asset_id in record.sub_asset_ids:
    #             if sub_asset_id.include_asset:
    #                 rollup_premium += sub_asset_id.premium
    #         record.rollup_premium = rollup_premium
    #
    # @api.depends('premium')
    # def compute_cumulative_rollup_premium(self):
    #     for record in self:
    #         record.write({
    #             'cumulative_value': record.rollup_premium + record.premium
    #         })

    def action_add_dependant_plus_calculate(self):
        dependent = self.env['res.partner']
        for sub_asset_id in self.sub_asset_ids:
            if sub_asset_id.full_name and not sub_asset_id.processed:
                dependent.create({
                    'parent_id': self.partner_id.id,
                    'name': sub_asset_id.full_name,
                    'date_of_birth': sub_asset_id.date_of_birth,
                    'c_relationship': sub_asset_id.c_relationship.id,
                    'relationship_gender': sub_asset_id.relationship_gender,
                    'dependant': True,
                    'image_1920': sub_asset_id.photo_field
                })
                sub_asset_id.write({
                    'processed': True
                })
                self.purchase_units = self.purchase_units + 1
        self.action_main_get_quote_calculator()
        form_view = self.product_form_view
        if not form_view:
            raise UserError('There is no form. Contact Support')
        else:
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Member Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': int(self.id)
                    }

    def action_reset_plus_calculate(self):
        self.write({
            'asset_value': 0
            })


    @api.model
    def action_get_attachment(self):
        for rec in self:
            quotation_template_name = self.env['product.template'].search([('quotation_template', '=', rec.product_id_asset.quotation_template)], limit=1)
            if quotation_template_name:
                extract = quotation_template_name.quotation_template
                quotation_template = self.env['ir.actions.report'].search([('report_name', '=', extract)], limit=1).id
                if quotation_template:
                    pdf = self.env['ir.actions.report'].sudo()._render_qweb_pdf(quotation_template, [rec.id])[0]
                    pdf_name = str(rec.product_sub_type.name) + str(' Insurance : ') + str(rec.partner_id.name) + str('.pdf')
                    data_record = base64.b64encode(pdf)
                    ir_values = {
                        'name': pdf_name,
                        'type': 'binary',
                        'datas': data_record,
                        'store_fname': data_record,
                        'res_model': 'sale.order',
                        'res_id': rec.id,
                        'mimetype': 'application/pdf',
                    }
                    data_id = self.env['ir.attachment'].with_user(1).create(ir_values)
                    local_url = data_id.local_url

                    if rec.yebo_ai > 0:
                        source_record = self.env['api.inputs'].with_user(1).search([('id', '=', rec.yebo_ai)])
                        if source_record:
                            url_base = self.env['ir.config_parameter'].with_user(1).get_param('web.base.url')
                            full_url = str(url_base) + str(local_url)
                            source_record.write({
                                # 'attachments': data_record,
                                'attachment_name': pdf_name,
                                'attachment_id': data_id.id,
                                'attachment_string': full_url
                            })

    def register_asset_to_partner(self):
        print('asset type name : ', self.asset_type_name)
        if not self.discard_registration:
            if not self.asset_type_name:
                prod_asset_type_name = self.asset_type.product_sub_type
            else:
                prod_asset_type_name = self.asset_type_name
            print('ASSET TYPE NAME : ', prod_asset_type_name)
            if prod_asset_type_name == 'Vehicle':
                check_asset = self.env['customer.assets'].search([('license_plate', '=', self.license_plate)])
                if not check_asset:
                    asset_name = str(self.vehicle_brand_name) + str(' ') + str(self.vehicle_model_name) + str(' - ') + str(self.license_plate)
                    asset_name = asset_name.replace('False', '')
                    check_asset.create({
                        'name': asset_name,
                        'partner_id': self.partner_id.id,
                        'asset_type': self.asset_type.id,
                        'sales_order': self.id,
                        'asset_value': self.asset_value_stored,
                        'license_plate': self.license_plate,
                        'asset_sub_type': self.vehicle_type.name,
                        'vehicle_brand': self.vehicle_brand_id,
                        'vehicle_model': self.vehicle_model.id,
                        'vin_sn': self.vin_sn,
                        'manufacture_year': self.manufacture_year

                    })
                else:
                    check_asset.write({
                        'asset_value': self.asset_value_stored
                    })
            if prod_asset_type_name == 'Gadget':
                check_asset = self.env['customer.assets'].search([('gadget_serial_number', '=', self.gadget_serial_number)])
                if not check_asset:
                    asset_name = str(self.gadget_manufacturer.name) + str(' ') + str(self.gadget_type_name)
                    asset_name = asset_name.replace('False', '')
                    check_asset.create({
                        'name': asset_name,
                        'partner_id': self.partner_id.id,
                        'asset_type': self.asset_type.id,
                        'sales_order': self.id,
                        'asset_value': self.asset_value_stored,
                        'gadget_serial_number': self.gadget_serial_number,
                        'gadget_manufacturer': self.gadget_manufacturer.id,
                        'gadget_type': self.gadget_type.id,
                        'product_name': self.product_name
                    })
                else:
                    check_asset.write({
                        'asset_value': self.asset_value_stored
                    })

    def action_lock_quote(self):
        self.write({
            'quote_locked': True
        })

    def action_unlock_quote(self):
        self.write({
            'quote_locked': False
        })


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    line_asset_type = fields.Char(string='Line Asset Type')
    temp_price = fields.Float(string='Temporary Price', store=True)

