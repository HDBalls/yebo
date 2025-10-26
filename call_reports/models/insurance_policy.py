import datetime
from .api_executor import RestAPI, CSRestAPI
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

import base64



class InsurancePolicy(models.Model):
    _name = 'insurance.policy'
    _inherit = 'mail.thread'
    _description = "Insurance Policies"

    name = fields.Char(string='Name', required=True, copy=False, readonly=True, index=True, default=lambda self: _('New'))
    partner_id = fields.Many2one('res.partner', string='Customer', required=True)
    duration_type = fields.Selection([('oneoff', 'One-Off'), ('days', 'Days'), ('weeks', 'Weeks'), ('months', 'Months'), ('year', 'Year')], default='year', string='Duration Type')
    policy_duration = fields.Integer(string='Policy Duration', required=True)
    policy_expiration = fields.Datetime(compute='calculate_expiry_date', string='Expiration')
    policy_expiration_endorsement = fields.Datetime()
    start_date = fields.Datetime(string='Date Started', default=fields.Date.context_today, required=True)
    start_date_date = fields.Date(default=fields.Date.context_today)
    close_date = fields.Datetime(string='Date Closed', readonly=True)
    invoice_ids = fields.One2many('account.move', 'insurance_id', string='Invoices', readonly=True)
    so_id = fields.Integer('Sales Order Id')
    employee_id = fields.Many2one(
        'hr.employee', string='Agent', required=False, default=1)
    ins_employee_id = fields.Many2one('hr.employee', string='Salesperson',
                                      help='The internal user in charge of this contact.', default=1)
    user_id = fields.Many2one(
        'res.users', string='Related User', copy=False)
    commission_rate = fields.Float(related='employee_id.commission_rate', string='Commission Percentage')
    policy_id = fields.Many2one(
        'policy.details', string='Policy Id', required=False)
    # currency_id = fields.Many2one(
    #     'res.currency', string='Currency', required=True,
    #     default=lambda self: self.env.user.company_id.currency_id.id)
    currency_id = fields.Many2one('res.currency', string='Currency', default=120)
    amount = fields.Monetary(string='Amount')
    asset_value = fields. Float(string='Asset Value')
    state = fields.Selection(
        [('draft', 'Draft'), ('Awaiting Approval', 'Awaiting Approval'), ('confirmed', 'Active'), ('closed', 'Closed'), ('expired', 'Expired')],
        required=True, default='draft')
    hide_inv_button = fields.Boolean(copy=False)
    note_field = fields.Html(string='Comment')
    '''The below fields are being inherited from the old policies'''
    policy_type_id = fields.Many2one(
        'policy.type', string='Policy Type Id', required=False)
    assets_type = fields.Many2one('product.sub.type', string='Insurance Type', required=False)
    assets_type_name = fields.Char(related='assets_type.name', string='Cover Type')
    coverType = fields.Char()
    NumberOfSeats = fields.Integer()
    VehicleColour = fields.Char()
    policy_type = fields.Many2one('product.template', string='Policy Type', store=True)
    requires_discharge_voucher = fields.Boolean(related='policy_type.requires_discharge_voucher')
    policy_type_group = fields.Char(related='policy_type.product_sub_type.name')
    discharge_voucher_template = fields.Char(related='policy_type.discharge_voucher_template')
    policy_type_name = fields.Char(related='policy_type.name', string='Policy Type', store=True)
    policy_type_terms = fields.Html(related='policy_type.terms', string='Policy Terms')
    policy_type_clauses = fields.Html(related='policy_type.policy_clauses', string='Policy Terms')
    endorsement_comments = fields.Html('Endorsement Notes', store=True)
    policy_clauses = fields.Html(related='policy_type.policy_clauses', string='Policy Clauses')
    policy_comments = fields.Html(related='policy_type.policy_comments', string='Policy Comments')
    payment_type = fields.Selection(
        [('fixed', 'Fixed'), ('installment', 'Installment'), ('oneoff', 'One-Off')],
        required=True, default='fixed')
    company_id = fields.Many2one('res.company', 'Company')
    awaiting_approval = fields.Boolean('Awaiting Approval')
    approval_needed = fields.Boolean('Awaiting Approval?')
    approval_required = fields.Boolean(related='company_id.approval_on_policies')
    approval_requested = fields.Boolean('Approval Requested', store=True)
    yebo_ai = fields.Integer(default=0)

    # VEHICLES
    vehicle_brand = fields.Many2one('car.vehicle.model.brand', string='Brand_id')
    vehicle_brand_name = fields.Char(related='vehicle_brand.name', string='Brand')
    vehicle_model = fields.Many2one('car.vehicle.model', string='Model Id')
    vehicle_model_name = fields.Char(related='vehicle_model.name', string='Model')
    vehicle_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_type')]",
                                   string='Vehicle Type')
    vehicle_usage = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_usage')]",
                                    string='Vehicle Usage')
    license_plate = fields.Char('License Plate', help='Vehicle license plate')
    vin_sn = fields.Char('VIN Number', store=True)
    chassis_sn = fields.Char('Chassis Number', store=True)
    manufacture_year = fields.Char(string='Year of Manufacture')

    # GADGETS
    gadget_manufacturer = fields.Char('Gadget Manufacturer')
    gadget_type_name = fields.Char('Gadget Type')
    gadget_serial_number = fields.Char('Serial Number')

    def action_confirm_insurance(self):
        if self.amount > 0:
            self.state = 'confirmed'
            self.hide_inv_button = True
        else:
            raise UserError(_("Amount should be greater than zero"))

    def action_get_claim_details(self):
        ctx = self.env['claim.details']
        model = ctx.create({
            'insurance_id': self.id,
            'ins_employee_id': self.ins_employee_id.id,
            'ins_employee_id_claim': self.env.user.employee_id.id,
            'partner_id': self.partner_id,
            'company_id': self.partner_id.company_id.id,
            'employee_id': self.partner_id.user_id.employee_id.id
        })
        form_view_id = self.env.ref("call_reports.insurance_details_claim_popup_form").id
        return {'name': 'Incident Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'claim.details',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'res_id': model.id
                }

    def action_create_endorsement(self):
        ctx = self.env['endorsements']
        model = ctx.create({
            'insurance_id': self.id

        })

        return {
            'name': 'Endorsement Details',
            'type': 'ir.actions.act_window',
            'res_model': 'endorsements',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'current',
            'res_id': model.id
        }

    def action_create_invoice(self):
        created_invoice = self.env['account.move'].with_user(1).create({
            'move_type': 'out_invoice',
            'invoice_date': fields.Date.context_today(self),
            'partner_id': self.partner_id.id,
            'invoice_user_id': self.env.user.id,
            'invoice_origin': self.name,
            'ins_invoice_type': 'Claim',
            'invoice_line_ids': [(0, 0, {
                'account_id': int(
                    self.with_context(force_company=self.partner_id.id).partner_id.property_account_receivable_id),
                'partner_id': int(self.partner_id.id),
                'name': 'Invoice For Insurance',
                'quantity': int('1'),
                'credit': float(self.amount)
            })],
        })
        self.invoice_ids = created_invoice
        if self.policy_id.payment_type == 'fixed':
            self.hide_inv_button = False

    def action_close_insurance(self):
        for records in self.invoice_ids:
            if records.state == 'paid':
                raise UserError(_("All invoices must be paid"))
        self.state = 'closed'
        self.close_date = fields.Date.context_today(self)
        self.hide_inv_button = False
        close_asset = self.env['customer.assets'].search([('policy_id', '=', self.id)])
        if close_asset:
            close_asset.write({
                'currently_insured': False
            })

    def action_auto_close_insurance(self):
        targets = self.env['insurance.policy'].with_user(1).search([('state', '!=', 'closed')])
        for target in targets:
            if target.policy_expiration:
                if target.policy_expiration < fields.datetime.now():
                    target.state = 'expired'
                    target.close_date = fields.datetime.now()
                    target.hide_inv_button = False
                    close_asset = self.env['customer.assets'].search([('policy_id', '=', target.id)])
                    if close_asset:
                        close_asset.write({
                            'currently_insured': False
                        })

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code(
                'insurance.policy') or 'New'
        return super(InsurancePolicy, self).create(vals)

    def get_claims(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Claims',
            'view_mode': 'tree',
            'res_model': 'claim.details',
            'domain': [('insurance_id', '=', self.id)],
            'context': "{'create': False}"
        }

    def compute_count_claims(self):
        for record in self:
            record.claims_count = self.env['claim.details'].search_count(
                [('insurance_id', '=', self.id), ('soft_delete', '=', False)])

    claims_count = fields.Integer(compute='compute_count_claims')

    def compute_count_members(self):
        for record in self:
            record.num_members = self.env['res.partner'].search_count([('parent_id', '=', self.partner_id.id)])

    num_members = fields.Integer(compute='compute_count_members')

    def get_endorsements(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Endorsements',
            'view_mode': 'tree',
            'res_model': 'endorsements',
            'domain': [('insurance_id', '=', self.id)],
            'context': "{'create': False}"
        }

    def compute_count_endorsements(self):
        for record in self:
            record.endorsements_count = self.env['endorsements'].search_count(
                [('insurance_id', '=', self.id)])

    endorsements_count = fields.Integer(compute='compute_count_endorsements')

    @api.model
    def action_copy_insurance_specific_attachment(self):
        try:
            if self.id:
                pdf_name = str(self.policy_return) + str('.pdf')
                data_record = self.policy_certificate
                # data_record = base64.b64encode(self.policy_certificate)
                ir_values = {
                    'name': pdf_name,
                    'public': True,
                    'type': 'binary',
                    'datas': data_record,
                    'store_fname': data_record,
                    'res_model': 'insurance.policy',
                    'res_id': self.id,
                    'mimetype': 'application/pdf',
                }
                print('ENTERED PDF COPY')
                data_id = self.env['ir.attachment'].with_user(1).create(ir_values)
                local_url = data_id.local_url

                # SEND POLICY BY EMAIL
                if self.partner_id.email:
                    data_id_copy = data_id.copy()
                    data_id_copy.write({
                        'public': False
                    })
                    template_name = 'NAICOM Insurance Policy - CORNERSTONE INSURANCE'
                    template_id = self.env['mail.template'].search([('name', '=', template_name)], limit=1)
                    if template_id:
                        template = template_id
                        template.attachment_ids = [(6, 0, [data_id_copy.id])]
                        email_values = {'email_to': self.partner_id.email,
                                        'email_from': 'policies@yebo.ai'}
                        template.send_mail(self.id, email_values=email_values, force_send=True)
                        template.attachment_ids = [(3, data_id.id)]

                    # END OF SEND EMAIL

                if self.yebo_ai > 0:
                    source_record = self.env['api.inputs'].with_user(1).search([('id', '=', self.yebo_ai)])
                    if source_record:
                        url_base = self.env['ir.config_parameter'].with_user(1).get_param('web.base.url')
                        full_url = str(url_base) + str(local_url)
                        source_record.write({
                            # 'attachments': data_record,
                            'attachment_name': pdf_name,
                            'attachment_id': data_id.id,
                            'attachment_string': full_url
                        })

                        return True
        except Exception as e:
            error_model = self.env['exception.handling']
            log = error_model.create({
                'model': self._description,
                'employee_name': self.env.user.name,
                'record_name': self.name,
                'error_message': str(e)
            })
            # raise UserError('An error occurred while creating the policy.')
            return {'status': False, 'message': "An error occurred while creating the external policy.", "error": str(e)}

    @api.model
    def action_get_policy_attachment(self):
        try:
            if self.id:
                print('ENTERED ATTACHMENTS')
                # local_url = False
                policy_template_name = self.env['product.template'].search(
                    [('id', '=', self.policy_type.id)])
                if policy_template_name:
                    extract = policy_template_name.policy_template
                    # print(str('EXTRACT: ') + str(extract))
                    policy_template = self.env['ir.actions.report'].search([('report_name', '=', extract)], limit=1).id
                    if policy_template:
                        pdf = self.env['ir.actions.report'].sudo()._render_qweb_pdf(policy_template, [self.id])[0]
                        pdf_name = str(self.name) + str(' Policy : ') + str(self.partner_id.name) + str('.pdf')
                        data_record = base64.b64encode(pdf)
                        ir_values = {
                            'name': pdf_name,
                            'public': True,
                            'type': 'binary',
                            'datas': data_record,
                            'store_fname': data_record,
                            'res_model': 'insurance.policy',
                            'res_id': self.id,
                            'mimetype': 'application/pdf',
                        }
                        data_id = self.env['ir.attachment'].with_user(1).create(ir_values)
                        local_url = data_id.local_url

                        # Get existing attachments, detach and add to policy
                        check_attachments = self.env['ir.attachment'].search([('res_id', '=', self.so_id), ('res_model', '=', 'sale.order')])
                        if check_attachments:
                            for check_attachment in check_attachments:
                                check_attachment.write({
                                    'res_id': self.id,
                                    'res_model': 'insurance.policy',
                                    'public': True
                                })

                                # Send via email to customer
                        if self.partner_id.email:
                            data_id_copy = data_id.copy()
                            data_id_copy.write({
                                'public': False
                            })
                            if self.endorsements_count > 0:
                                template_name = str('Insurance Endorsement - ') + str(self.company_id.name)
                            else:
                                # template_name = str('Insurance Policy - ') + str(self.company_id.name)
                                template_name = 'NAICOM Insurance Policy - CORNERSTONE INSURANCE'
                            template_id = self.env['mail.template'].search([('name', '=', template_name)], limit=1)
                            if template_id:
                                template = template_id
                                template.attachment_ids = [(6, 0, [data_id_copy.id])]
                                email_values = {'email_to': self.partner_id.email,
                                                'email_from': 'policies@yebo.ai'}
                                template.send_mail(self.id, email_values=email_values, force_send=True)
                                template.attachment_ids = [(3, data_id.id)]

                        if self.yebo_ai > 0:
                            source_record = self.env['api.inputs'].with_user(1).search([('id', '=', self.yebo_ai)])
                            if source_record:
                                url_base = self.env['ir.config_parameter'].with_user(1).get_param('web.base.url')
                                full_url = str(url_base) + str(local_url)
                                source_record.write({
                                    # 'attachments': data_record,
                                    'attachment_name': pdf_name,
                                    'attachment_id': data_id.id,
                                    'attachment_string': full_url
                                })

                        return True
        except Exception as e:
            error_model = self.env['exception.handling']
            log = error_model.create({
                'model': self._description,
                'employee_name': self.env.user.name,
                'record_name': self.name,
                'error_message': str(e)
            })
            # raise UserError('An error occurred while creating the policy.')
            return {'status': False, 'message': "An error occurred while creating the policy.", "error": str(e)}

    @api.depends('policy_expiration_endorsement')
    def calculate_expiry_date(self):
        for rec in self:
            if rec.policy_expiration_endorsement:
                rec.write({
                    'policy_expiration': rec.policy_expiration_endorsement
                })
                rec.action_get_policy_attachment()
            else:
                start_date = rec.start_date
                if rec.duration_type == 'days':
                    expiration_date = start_date + datetime.timedelta(days=int(rec.policy_duration))
                elif rec.duration_type == 'weeks':
                    expiration_date = start_date + datetime.timedelta(days=int(rec.policy_duration * 7))
                elif rec.duration_type == 'months':
                    expiration_date = start_date + datetime.timedelta(days=int(rec.policy_duration * 30))
                elif rec.duration_type == 'year':
                    expiration_date = start_date + datetime.timedelta(days=int(rec.policy_duration * 365))
                else:
                    expiration_date = False
                rec.write({
                    'policy_expiration': expiration_date,
                    'expiration_date_date': expiration_date
                })

    expiration_date_date = fields.Date()


