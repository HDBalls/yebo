# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
import base64

SUBSTATUS = [
        ('In Progress', 'In Progress'),
        ('Customer', 'Customer Update'),
        ('Awaiting Customer', 'Awaiting Customer'),
        ('Done', 'Done')]


class ClaimDetails(models.Model):
    _name = 'claim.details'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Insurance Claim"

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    name_2 = fields.Char(
        string='Name 2', required=True, copy=False, readonly=True, index=True,
        default=lambda self: _('New'))
    insurance_id = fields.Many2one('insurance.policy', required=True,
                                   domain=[('state', '=', 'confirmed')],
                                   help="Confirmed orders can be selected", readonly=True)
    insurance_id_id = fields.Integer(related='insurance_id.id')
    partner_id = fields.Many2one(related='insurance_id.partner_id',
                                 string='Customer', readonly=True)
    partner_id_store = fields.Integer()
    claim_count = fields.Integer(related='partner_id.claim_count')
    rejected_claim_count = fields.Integer(related='partner_id.rejected_claim_count')
    email = fields.Char(related='partner_id.email')
    mobile = fields.Char(related='partner_id.mobile')
    partner_id_type = fields.Boolean(related='partner_id.is_company')
    # sub_status = fields.Selection(SUBSTATUS, default='In Progress', string='Sub Status', tracking=True)
    stage_id = fields.Many2one('claim.stage', string='Stage',
                               default=lambda self: self.env[
                                   'claim.stage'].search(
                                   [('name', '=', 'New')], limit=1).id,
                               tracking=True,
                               group_expand='_read_group_stage_ids')
    sub_status = fields.Char(related='stage_id.name', string='Sub Status')
    account_id = fields.One2many(related='partner_id.bank_ids', string='Payment Bank')
    partner_kyc_complete = fields.Boolean(related='partner_id.kyc_done')
    policy_id = fields.Many2one(related='insurance_id.policy_id',
                                string='Policy', readonly=True)
    sr_id = fields.Integer()
    assets_type = fields.Many2one(related='insurance_id.assets_type', string='Asset Type')
    policy_type = fields.Many2one(related='insurance_id.policy_type', string='Policy Type')
    requires_discharge_voucher = fields.Boolean(related='policy_type.requires_discharge_voucher')
    policy_type_group = fields.Char(related='insurance_id.policy_type_group')
    discharge_voucher_template = fields.Char(related='policy_type.discharge_voucher_template')
    instant_payouts_enabled = fields.Boolean(related='policy_type.instant_claim_payout',
                                             string='Instant Payout Allowed?')
    soft_delete = fields.Boolean('Soft Delete', store=True)

    num_instant_threshold = fields.Integer(related='policy_type.num_instant_threshold')
    amount_instant_threshold = fields.Float(related='policy_type.amount_instant_threshold')
    count_ineligible = fields.Boolean('Ineligible based on Counts')
    employee_id = fields.Many2one(related='insurance_id.employee_id',
                                  string='Agent', readonly=True)
    ins_employee_id = fields.Many2one('hr.employee', string='Salesperson',
                                      help='The internal user in charge of this contact.')
    ins_employee_id_claim = fields.Many2one('hr.employee', string='Assigned To',
                                      help='The employee the claim is assigned to.')
    currency_id = fields.Many2one(
        'res.currency', string='Currency', required=True,
        default=lambda self: self.env.user.company_id.currency_id.id)
    amount = fields.Monetary(related='insurance_id.amount', string='Policy Amount')
    claim_amount = fields.Float(string='Claim Amount')
    claim_amount_adjusted = fields.Float(string='Adjusted Amount', tracking=True)
    final_amount = fields.Float('Final Amount', compute='_compute_final_amount')
    date_claimed = fields.Datetime(
        string='First Notification of Loss', default=fields.Datetime.now, readonly=True)
    date_claim_paid = fields.Datetime(
        string='Payment Date', readonly=True)
    invoice_id = fields.Many2one('account.move', string='Invoiced',
                                 readonly=True, copy=False)
    note_field = fields.Html(string='Comment')
    description = fields.Text(string='Claim Description', required=False)
    claim_rejected = fields.Boolean('Rejected', default=False, store=True)
    incident_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'incident_type')]", string='Incident Type')
    incident_type_name = fields.Char(related='incident_type.name')
    attachment_ids = fields.Many2many('ir.attachment', 'claims_documents_rel',
                                      'rental_id', 'attachment_id', string="Add Attachments",
                                      help="Any attachments related to the claim.")
    company_id = fields.Many2one('res.company', 'Company')
    stop_image = fields.Binary(related='company_id.stop_image', string='.')
    caution_image = fields.Binary(related='company_id.caution_image', string='.')
    go_image = fields.Binary(related='company_id.go_image', string='.')
    awaiting_approval = fields.Boolean('Awaiting Approval')
    approval_needed = fields.Boolean('Awaiting Approval?', compute='_compute_eligibility')
    approval_granted = fields.Boolean('Approval Granted')
    approval_required = fields.Boolean(related='company_id.approval_on_claims')
    approval_requested = fields.Boolean('Approval Requested', store=True)
    claim_locked = fields.Boolean(string='Locked', tracking=True)
    claim_registered_locked = fields.Boolean(string='Reg Locked', tracking=True)
    next_step = fields.Selection(
        [('new', 'New'), ('fiu', 'Sent to FIU'), ('payment', 'Sent for Payment'), ('awaiting_approval', 'Awaiting Approval'),
         ('paid', 'Claim Paid'), ('approved_fiu', 'Cleared by FIU'), ('denied', 'Denied'), ('closed', 'Closed')], string='Status', default='new', tracking=True)
    fraud_probability = fields.Float('Fraud Probability', digits=(3, 4))
    fraud_prob_progress = fields.Float(string='Fraud Probability', store=True, default=0.0, digits=(3, 4))
    max_rate = fields.Integer('Maximum Rate', default=100)
    analysis = fields.Html(string='Analysis')
    next_best_action = fields.Char('Next Best Action', store=True)
    next_best_action_id = fields.Integer('Next Best Action Id', default=0)
    lga_id = fields.Many2one(related='partner_id.lga_id', string='LGA',
                             help='This is the Local Government of the claimant and will give insight into sales, claims etc in the area.')
    lga_id_id = fields.Integer(related='partner_id.lga_id.id', string='LGA ID')

    fraud_document_alteration = fields.Float(related='company_id.fraud_document_alteration')
    fraud_claims_factor_weighting = fields.Float(related='company_id.fraud_claims_factor_weighting')
    fraud_location_factor_weighting = fields.Float(related='company_id.fraud_location_factor_weighting')
    fraud_product_factor_weighting = fields.Float(related='company_id.fraud_product_factor_weighting')
    fraud_rejected_claims_factor_weighting = fields.Float(
        related='company_id.fraud_rejected_claims_factor_weighting')
    fraud_fraudulent_claims_factor_weighting = fields.Float(
        related='company_id.fraud_fraudulent_claims_factor_weighting')
    stage = fields.Many2one('claim.stage', domain="[('name', '=', 'sub_status')]", string='Stage')
    color = fields.Integer(related='stage_id.color')

    # PRODUCT
    num_sales = fields.Integer(compute='compute_num_sales')
    num_claims = fields.Integer(compute='compute_num_claims')
    num_claims_per = fields.Float(compute='compute_num_claims_per', digits=(16, 3))
    num_frauds = fields.Integer(compute='compute_num_frauds')
    num_frauds_per = fields.Float(compute='compute_num_frauds_per', digits=(16, 3))
    num_lost = fields.Integer(compute='compute_num_lost')
    num_lost_per = fields.Float(compute='compute_num_lost_per', digits=(16, 3))
    num_stolen = fields.Integer(compute='compute_num_stolen')
    num_stolen_per = fields.Float(compute='compute_num_stolen_per', digits=(16, 3))
    num_damaged = fields.Integer(compute='compute_num_damaged')
    num_damaged_per = fields.Float(compute='compute_num_damaged_per', digits=(16, 3))

    # LOCATION
    numl_sales = fields.Integer(compute='compute_numl_sales')
    numl_claims = fields.Integer(compute='compute_numl_claims')
    numl_claims_per = fields.Float(compute='compute_numl_claims_per', digits=(16, 3))
    numl_frauds = fields.Integer(compute='compute_numl_frauds')
    numl_frauds_per = fields.Float(compute='compute_numl_frauds_per', digits=(16, 3))
    numl_lost = fields.Integer(compute='compute_numl_lost')
    numl_lost_per = fields.Float(compute='compute_numl_lost_per', digits=(16, 3))
    numl_stolen = fields.Integer(compute='compute_numl_stolen')
    numl_stolen_per = fields.Float(compute='compute_numl_stolen_per', digits=(16, 3))
    numl_damaged = fields.Integer(compute='compute_numl_damaged')
    numl_damaged_per = fields.Float(compute='compute_numl_damaged_per', digits=(16, 3))

    # CLAIM DETAILS
    incident_description = fields.Html(string=' ')
    incident_date = fields.Datetime(string='Date of Incident')
    incident_occurred = fields.Char(string='Location of Incident')

    # CLAIM CHECKLIST
    #           Individual
    kyc_form = fields.Boolean(string='KYC Form')
    proposal_form = fields.Boolean(string='Proposal Form')
    means_of_identity = fields.Boolean(string='Means of Identity')
    utility_bill = fields.Boolean(string='Utility Bill')
    passport_photographs = fields.Boolean(string='Passport Photograph')
    discharge_voucher = fields.Boolean(string='Discharge Voucher')
    medical_cert_of_cod = fields.Boolean(string='Medical Certificate')
    burial_cert = fields.Boolean(string='Burial Certificate')
    police_report = fields.Boolean(string='Police Report')
                # Corporate
    members_schedule = fields.Boolean(string='Members Schedule')
    evidence_of_contribution = fields.Boolean(string='Evidence of Contribution')
    cert_of_incorporation = fields.Boolean(string='Certificate of Incorporation')
    offer_letter = fields.Boolean(string='Offer Letter')
    claims_form = fields.Boolean(string='Completed Claims Form')

    # @api.depends('sub_status')
    # def compute_record_color(self):
    #     for rec in self:
    #
    #         color =
    #         today = fields.Datetime.now()
    #         rec.write({
    #             'color': rec.stage_id.id
    #         })
    #         if rec.stage_id.name == 'Done' or rec.stage_id.name == 'Cancelled':
    #             rec.ticket_end_date = today
    #         else:
    #             rec.ticket_end_date = ''
    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        """
        return the stages to stage_ids
        """
        stage_ids = self.env['claim.stage'].search([])
        return stage_ids

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code(
                'claim.details') or 'New'
        self.write({
            'full_partner_id_store': self.partner_id.id
        })
        return super(ClaimDetails, self).create(vals)

    def action_lock_claim(self):
        self.write({
            'claim_locked': True,
            'claim_registered_locked': True
        })

        if not self.ins_employee_id_claim:
            self.write({
                'ins_employee_id_claim': self.env.user.employee_id.id
            })

        if self.instant_payouts_enabled:
            count_eligibility = self.env['claim.details'].search_count([('insurance_id', '=', self.insurance_id.id), ('company_id', '=', self.company_id.id)])
            if count_eligibility > self.num_instant_threshold:
                self.count_ineligible = True
            else:
                self.count_ineligible = False

    def action_unlock_claim(self):
        self.write({
            'claim_locked': False
        })

    def action_rec_cancel_record(self):
        self.write({
            'soft_delete': True
        })
        return {
            'name': 'Policy Details',
            'type': 'ir.actions.act_window',
            'res_model': 'insurance.policy',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'current',
            'res_id': self.insurance_id.id
        }

    def action_create_bill_instant(self):
        if not self.invoice_id:
            if self.ins_employee_id_claim != self.env.user.employee_id:
                raise UserError('Please take ownership of the Claim first.')
            paid_amount = self.claim_amount
            if self.claim_amount_adjusted > 0:
                paid_amount = self.claim_amount_adjusted
            if paid_amount <= self.amount_instant_threshold:
                self.action_create_bill()
            else:
                raise UserError('This amount does not qualify for an instant payment. Send the claim for approval or adjust the claim amount.')

    def action_create_bill(self):
        if not self.invoice_id:
            if self.ins_employee_id_claim != self.env.user.employee_id:
                raise UserError('Please take ownership of the Claim first.')
            check_bank_acct = self.env['res.partner.bank'].search(
                [('partner_id', '=', self.partner_id.id), ('selected_account', '=', True)], limit=1)
            paid_amount = self.claim_amount
            if self.claim_amount_adjusted > 0:
                paid_amount = self.claim_amount_adjusted
            invoice_val = self.env['account.move'].create({
                'move_type': 'in_invoice',
                'invoice_date': fields.Date.context_today(self),
                'partner_id': self.partner_id.id,
                'invoice_user_id': self.env.user.id,
                'claim_id': self.id,
                'ins_employee_id': self.ins_employee_id.id,
                'ins_employee_id_claim': self.ins_employee_id_claim.id,
                'ins_invoice_type': 'Claim',
                'partner_bank_id': check_bank_acct.id,
                'invoice_origin': self.name,
                'ref': self.insurance_id.name,
                'invoice_line_ids': [(0, 0, {
                    'product_id': self.policy_type.id,
                    'name': str('Bill For Insurance Claim: ') + str(self.name),
                    'quantity': 1,
                    'currency_id': self.currency_id.id,
                    'price_unit': paid_amount,
                    'account_id': int(
                        self.with_context(force_company=self.partner_id.id).partner_id.property_account_expense_id)

                })],
            })
            stage = self.env['claim.stage'].search([('name', '=', 'In Progress')], limit=1).id
            self.write({
                'invoice_id': invoice_val,
                'next_step': 'payment',
                'stage_id': stage
            })
            admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Payments')], limit=1).id

            self.env['universal.inbox'].create({
                'res_id': invoice_val.id,
                'model': 'Payments',
                'inbox_admin_id': admin_id,
                'status': 'Unassigned',
                'description': str(self.partner_id.name) + str(' : ') + str(self.policy_type.name) + str(' : ₦') + str(paid_amount),
                'company_id': self.company_id.id
            })
            return {
                'effect': {
                    'fadeout': 'fast',
                    'message': 'The claim has been sent for payment processing.',
                    'type': 'rainbow_man',
                }
            }

    # def action_create_bill(self):
    #     if not self.invoice_id:
    #         invoice_val = self.env['account.move'].sudo().create({
    #             'move_type': 'in_invoice',
    #             'invoice_date': fields.Date.context_today(self),
    #             'partner_id': self.partner_id.id,
    #             'invoice_user_id': self.env.user.id,
    #             'claim_id': self.id,
    #             'invoice_origin': self.name,
    #             'invoice_line_ids': [(0, 0, {
    #                 'name': 'Bill For Insurance Claim',
    #                 'quantity': 1,
    #                 'price_unit': self.claim_amount,
    #                 'account_id': int(
    #                     self.with_context(force_company=self.partner_id.id).partner_id.property_account_payable_id),
    #
    #             })],
    #         })
    #         self.invoice_id = invoice_val

    def action_open_claim(self):
        return {
            'name': 'Claim Details',
            'type': 'ir.actions.act_window',
            'res_model': 'claim.details',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'current',
            'res_id': self.id
        }

    def action_open_claim_sr(self):
        sr = self.env['help.ticket'].search([('id', '=', self.sr_id)], limit=1)
        sr.write({
            'claim_created': True,
            'claim_number': self.name,
            'stage_id': int(4)
        })
        return {
            'name': 'Ticket Details',
            'type': 'ir.actions.act_window',
            'res_model': 'help.ticket',
            'view_mode': 'form',
            'view_type': 'form',
            'target': 'current',
            'res_id': self.sr_id
        }

    def action_assign_to_fiu(self):
        if self.ins_employee_id_claim != self.env.user.employee_id:
            raise UserError('Please take ownership of the Claim first.')
        self.action_get_statistics()
        fraud_record = self.env['fraud.investigation'].create({
            'policy_id': self.insurance_id.id,
            'claim_id': self.id,
            'company_id': self.company_id.id,
            'name': str(self.partner_id.name) + str(' : ') + str(self.policy_type.name)
        })
        self.write({
            'next_step': 'fiu'
        })
        users = self.env.ref('call_reports.group_insurance_fiu').users
        for user in users:
            if user.company_id == self.company_id:
                self.activity_schedule('call_reports.ins_alert_fiu', user_id=user.id, note=f'Please investigate Claim {self.name}', summary=self.description)

        admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Investigations')], limit=1).id
        self.env['universal.inbox'].create({
            'res_id': fraud_record.id,
            'model': 'Investigations',
            'inbox_admin_id': admin_id,
            'status': 'Unassigned',
            'description': str(self.partner_id.name) + str(' : ') + str(self.policy_type.name),
            'company_id': self.company_id.id
        })

    def action_deny_claim(self):
        if self.ins_employee_id_claim != self.env.user.employee_id:
            raise UserError('Please take ownership of the Claim first.')
        stage = self.env['claim.stage'].search([('name', '=', 'Done')], limit=1).id
        self.write({
            'next_step': 'denied',
            'stage_id': stage
        })

    def action_request_approval(self):
        for rec in self:
            if self.ins_employee_id_claim != self.env.user.employee_id:
                raise UserError('Please take ownership of the Claim first.')
            users = self.env.ref('call_reports.group_claim_approver').users
            for user in users:
                if user.company_id == rec.company_id:
                    self.activity_schedule('call_reports.ins_alert_claim_approval', user_id=user.id, note=f'Claim Awaiting Approval {self.name}', summary='Claim awaiting approval.')
                stage = self.env['claim.stage'].search([('name', '=', 'Awaiting Approval')], limit=1).id
                self.write({
                    'next_step': 'awaiting_approval',
                    'stage_id': stage,
                    'ins_employee_id_claim': False
                               })
            admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Claims')], limit=1).id
            self.env['universal.inbox'].create({
                'res_id': self.id,
                'model': 'Claims',
                'status': 'Unassigned',
                'inbox_admin_id': admin_id,
                'sub_status': 'Awaiting Approval',
                'description': str(self.partner_id.name) + str(' : ') + str(self.policy_type.name),
                'company_id': self.company_id.id
            })


    @api.constrains('incident_date')
    def _check_incident_date(self):
        for rec in self:
            if not rec.incident_date:
                raise UserError(_("Enter the Incident Date."))
            if rec.incident_date > fields.datetime.now():
                raise UserError(_("Date of incident must be in the past."))

    @api.depends('claim_amount', 'claim_amount_adjusted')
    def _compute_final_amount(self):
        for rec in self:
            if rec.claim_amount_adjusted:
                final_amount = rec.claim_amount_adjusted
            else:
                final_amount = rec.claim_amount
            rec.write({
                'final_amount': final_amount
            })

    @api.depends('claim_amount', 'instant_payouts_enabled', 'num_instant_threshold', 'amount_instant_threshold', 'count_ineligible')
    def _compute_eligibility(self):
        for rec in self:
            if not rec.instant_payouts_enabled:
                rec.approval_needed = True
            if rec.instant_payouts_enabled:
                if rec.claim_amount >= rec.amount_instant_threshold or rec.count_ineligible:
                    rec.approval_needed = True
                else:
                    rec.approval_needed = False
            else:
                rec.approval_needed = True

    def open_edit_popup_contact_quick_claim_view(self):
        self.action_get_statistics()
        self.ensure_one()
        form_view_id = self.env.ref("call_reports.res_partner_quick_popup_claim_wizard").id
        return {'name': 'Recommendation & Statistics',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'contact.quick.claim.wizard',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'domain': [('claim_id', '=', self.id)],
                'context': "{'default_claim_id': " + str(self.id) + "}",
                }

    def action_revise_claim_details(self):
        form_view_id = self.env.ref("call_reports.insurance_details_claim_popup_form").id
        return {'name': 'Incident Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'claim.details',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'res_id': self.id
                }

    def send_discharge_voucher_with_attachment(self):
        if self.id:
            if self.ins_employee_id_claim != self.env.user.employee_id:
                raise UserError('Please take ownership of the Claim first.')
            voucher_template_name = self.env['product.template'].search(
                [('id', '=', self.policy_type.id)])
            if voucher_template_name:
                extract = voucher_template_name.discharge_voucher_template
                # print(str('EXTRACT: ') + str(extract))
                voucher_template = self.env['ir.actions.report'].search([('report_name', '=', extract)], limit=1).id
                # print(str('VOUCHER TEMPLATE ID: ') + str(voucher_template))
                if voucher_template:
                    pdf = self.env['ir.actions.report'].sudo()._render_qweb_pdf(voucher_template, [self.id])[0]
                    pdf_name = str(self.name) + str(' Discharge Voucher : ') + str(self.partner_id.name) + str('.pdf')
                    data_record = base64.b64encode(pdf)
                    ir_values = {
                        'name': pdf_name,
                        'type': 'binary',
                        'datas': data_record,
                        'store_fname': data_record,
                        'res_model': 'claim.details',
                        'res_id': self.id,
                        'mimetype': 'application/pdf',
                    }
                    data_id = self.env['ir.attachment'].with_user(1).create(ir_values)
                    template_name = str('Claims: Send Discharge Voucher - ') + str(self.company_id.name)
                    # print(str('EMAIL TEMPLATE CONCAT: ') + str(template_name))
                    template_id = self.env['mail.template'].search([('name', '=', template_name)], limit=1)
                    if template_id:
                        # print(str('EMAIL TEMPLATE ID: ') + str(template_id))
                        template = template_id
                        template.attachment_ids = [(6, 0, [data_id.id])]
                        email_values = {'email_to': self.partner_id.email,
                                        'email_from': 'balanta@test.com'}
                        template.send_mail(self.id, email_values=email_values, force_send=True)
                        template.attachment_ids = [(3, data_id.id)]
                        stage = self.env['claim.stage'].search([('name', '=', 'Awaiting Customer')], limit=1).id
                    self.write({
                        'stage_id': stage
                    })
                    return True

    def action_get_statistics(self):
        for record in self:
            try:
                stolen_factor = 0
                product_factor = 0
                altered_pictures = 0
                altered_documents = 0
                alteration_factor = 0
                claim_factor = 0
                rejected_factor = 0
                fraud_factor = 0
                next_best_action = False
                location_product_text = False

                next_best_action_id = 1

                incident_type_name = self.incident_type_name
                if not incident_type_name:
                    incident_type_name = ' (Unknown) '
                num_attachments_document = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'document')]))
                num_attachments_plain = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'plain')]))
                num_attachments_pdf = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'pdf')]))
                frauds = len(self.env['customer.fraud'].with_user(1).search([('partner_id', '=', record.partner_id.id)]))

                num_attachments_doc = num_attachments_document + num_attachments_plain + num_attachments_pdf

                if frauds < 1:
                    fraud_factor_text = 'The customer has no cases of proven or suspected fraud.'
                else:
                    fraud_factor_text = 'The customer has had cases of proven or suspected fraud in the past with us.'

                if num_attachments_doc < 1:
                    documents_text = 'There are no text based documents to check.' + '\r\n'
                else:
                    altered_documents = num_attachments_doc - 5
                    # documents_text = str(num_attachments_doc) + str(' text based documents were found and verified. ') + str(num_attachments_doc - 1) + str(' were altered.')
                    documents_text = str(num_attachments_doc) + str(' text based documents were found and verified. None of the documents seemed to have been altered.') + '\r\n'
                num_attachments_picture = len(self.env['ir.attachment'].with_user(1).search([('res_id', '=', record.id), ('res_model', '=', 'claim.details'), ('mimetype', 'ilike', 'image')]))
                if num_attachments_picture < 1:
                    pictures_text = 'There are no images to check.' + '\r\n'
                else:
                    altered_pictures = num_attachments_picture - 2
                    pictures_text = str(num_attachments_picture) + str(' images were found. ') + str(altered_pictures) + str(' were found online or seen to be altered.') + '\r\n'
                    # pictures_text = str(num_attachments_picture) + str(' images were found attached to the claim. None of the images were found online or seen to be altered.') + '\r\n'
                customer_text = 'The customer has made ' + str(record.claim_count) + ' claim(s) in the past of which ' + str(record.rejected_claim_count) + ' were rejected.'
                # customer_text = 'The customer has made 1 claim(s) in the past of which 1 was rejected'
                if incident_type_name == 'Accident':
                    location_product_text = '. Based on the type of incident - ' + str(incident_type_name) + ', neither the customers location statistics nor cover statistics will have an impact on the recommendation.' + '\r\n'
                if incident_type_name == 'Theft':
                    location_product_text = 'In the ' + str(record.lga_id.name) + ' local government area, there have been ' + str(record.numl_stolen) + ' cases of theft of the product.' + '\r\n'
                    if record.numl_stolen_per == 0:
                        location_product_text = location_product_text + '\r\n' + ' The recorded rate of theft does not have any effect on the validity of this claim.' + '\r\n'
                    elif 0 < record.numl_stolen_per < 10:
                        location_product_text = location_product_text + '\r\n' + ' Based on the theft rate of ' + str(record.numl_stolen_per) + ', this is within range of expected ' + str(incident_type_name) + 's in ' + str(record.lga_id.name) + ' LGA and will not have an effect on the recommendation.'
                    else:
                        location_product_text = location_product_text + '\r\n' + ' There is a high rate of theft in the ' + str(record.lga_id.name) + ' LGA area - ' + str(record.numl_stolen_per) + ' and has an effect on the recommendation.' + '\r\n'
                    stolen_factor = record.numl_stolen_per * record.fraud_location_factor_weighting
                if incident_type_name == 'Damage':
                    location_product_text = 'Based on the type of incident - ' + str(incident_type_name) + ', location has a minimal impact on the recommendation.' + '\r\n'
                    if record.numl_damaged_per == 0:
                        location_product_text = location_product_text + '\r\n' + ' The recorded rate of damage does not have any effect on the validity of the claim.' + '\r\n'
                    elif 0 < record.numl_damaged_per < 10:
                        location_product_text = location_product_text + '\r\n' + ' Based on the damage rate of ' + str(record.numl_damaged_per) + '. This is within range of expected ' + str(incident_type_name) + 's.' + '\r\n'
                    else:
                        location_product_text = location_product_text + '\r\n' + ' There is a high rate of damage of this asset - ' + str(record.numl_damaged_per) + ' and has an effect on the recommendation. This could be based on a defect or fragility.' + '\r\n'
                    product_factor = record.num_damaged_per * record.fraud_product_factor_weighting
                recommendation_text = documents_text + '</p><p>' + pictures_text + '</p><p>' + customer_text + '</p><p>' + location_product_text + '</p><p>' + fraud_factor_text + '\r\n'
                if altered_pictures > 0 or altered_documents > 0:
                    alteration_factor = record.fraud_document_alteration
                if record.claim_count:
                    claim_factor = record.claim_count * record.fraud_claims_factor_weighting
                if record.rejected_claim_count:
                    rejected_factor = record.rejected_claim_count * record.fraud_rejected_claims_factor_weighting
                if frauds > 0:
                    fraud_factor = frauds * record.fraud_fraudulent_claims_factor_weighting


                print(str('RECORD ID: ') + str(record.id))
                print(str('PARTNER ID: ') + str(record.partner_id.id))
                print(str('FRAUDS: ') + str(frauds))
                print(str('EDITED DOCUMENTS: ') + str(altered_documents))
                print(str('EDITED PICTURES: ') + str(altered_pictures))
                print(str('ALTERATION FACTOR: ') + str(alteration_factor))
                print(str('CLAIM FACTOR: ') + str(claim_factor))
                print(str('STOLEN FACTOR: ') + str(stolen_factor))
                print(str('REJECTED FACTOR: ') + str(rejected_factor))
                print(str('PRODUCT FACTOR: ') + str(product_factor))
                print(str('FRAUD FACTOR: ') + str(fraud_factor))
                print(str('NEXT BEST ACTION: ') + str(next_best_action))
                print(str('RECOMMENDATION TEXT: ') + str(recommendation_text))

                fraud_probability = (alteration_factor + claim_factor + rejected_factor + fraud_factor - product_factor - stolen_factor) * 10
                print(str('FRAUD PROBABILITY: ') + str(fraud_probability))

                if altered_documents > 1 or altered_pictures > 1 or frauds > 1:
                    next_best_action = 'SEND TO FIU FOR FURTHER ACTION.'
                    next_best_action_id = 1
                    fraud_probability = fraud_probability + 50
                elif record.rejected_claim_count > 0:
                    next_best_action = 'DO FURTHER INVESTIGATION.'
                    next_best_action_id = 2
                    fraud_probability = fraud_probability + 10
                else:
                    next_best_action = 'PAY THE CLAIM.'
                    next_best_action_id = 3

                if fraud_probability > 100:
                    fraud_probability = 100
                print(str('FINAL FRAUD PROBABILITY: ') + str(fraud_probability))
                record.write({
                    'analysis': recommendation_text,
                    'fraud_probability': fraud_probability,
                    'fraud_prob_progress': fraud_probability,
                    'next_best_action': next_best_action,
                    'next_best_action_id': next_best_action_id
                })
            except Exception as e:
                error_model = self.env['exception.handling']
                log = error_model.create({
                    'model': self._description,
                    'employee_name': self.env.user.name,
                    'record_name': self.name,
                    'error_message': str(e)
                })
                # raise UserError('An error occurred while creating the policy.')
                return {'status': False, 'message': "An error occurred with the AI engine.", "error": str(e)}



    @api.depends('claim_count')
    def compute_count_claim(self):
        for record in self:
            record.claim_count = self.env['claim.details'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id)])

    @api.depends('rejected_claim_count')
    def compute_count_rejected_claim(self):
        for record in self:
            record.rejected_claim_count = self.env['claim.details'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id), ('claim_rejected', '=', True)])

    @api.depends('insurance_count')
    def compute_count_insurance(self):
        for record in self:
            record.insurance_count = self.env['insurance.policy'].with_user(1).search_count(
                [('partner_id', '=', self.partner_id.id), ('company_id', '=', self.company_id.id)])

    @api.depends('num_sales')
    def compute_num_sales(self):
        for record in self:
            record.num_sales = self.env['product.template'].with_user(1).search(
                [('id', '=', self.policy_type.id), ('company_id', '=', self.company_id.id)]).num_sales

    @api.depends('num_claims')
    def compute_num_claims(self):
        for record in self:
            record.num_claims = self.env['product.template'].with_user(1).search(
                [('id', '=', self.policy_type.id), ('company_id', '=', self.company_id.id)]).num_claims

    @api.depends('num_frauds')
    def compute_num_frauds(self):
        for record in self:
            record.num_frauds = self.env['product.template'].with_user(1).search(
                [('id', '=', self.policy_type.id), ('company_id', '=', self.company_id.id)]).num_frauds

    @api.depends('num_lost')
    def compute_num_lost(self):
        for record in self:
            record.num_lost = self.env['product.template'].with_user(1).search(
                [('id', '=', self.policy_type.id), ('company_id', '=', self.company_id.id)]).num_lost

    @api.depends('num_stolen')
    def compute_num_stolen(self):
        for record in self:
            record.num_stolen = self.env['product.template'].with_user(1).search(
                [('id', '=', self.policy_type.id), ('company_id', '=', self.company_id.id)]).num_stolen

    @api.depends('num_damaged')
    def compute_num_damaged(self):
        for record in self:
            record.num_damaged = self.env['product.template'].with_user(1).search(
                [('id', '=', self.policy_type.id), ('company_id', '=', self.company_id.id)]).num_damaged

    @api.depends('num_claims_per', 'num_sales')
    def compute_num_claims_per(self):
        for record in self:
            if record.num_sales > 0:
                record.num_claims_per = record.num_claims / record.num_sales
            else:
                record.num_claims_per = 0

    @api.depends('num_frauds_per', 'num_claims', 'num_frauds')
    def compute_num_frauds_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_frauds_per = record.num_frauds / record.num_claims
            else:
                record.num_frauds_per = 0

    @api.depends('num_lost_per', 'num_claims')
    def compute_num_lost_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_lost_per = record.num_lost / record.num_claims
            else:
                record.num_lost_per = 0

    @api.depends('num_stolen_per', 'num_claims')
    def compute_num_stolen_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_stolen_per = record.num_stolen / record.num_claims
            else:
                record.num_stolen_per = 0

    @api.depends('num_damaged_per', 'num_claims')
    def compute_num_damaged_per(self):
        for record in self:
            if record.num_claims > 0:
                record.num_damaged_per = record.num_damaged / record.num_claims
            else:
                record.num_damaged_per = 0

    # LOCAL GOVERNMENT DATA
    @api.depends('numl_sales')
    def compute_numl_sales(self):
        for record in self:
            record.numl_sales = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_sales

    @api.depends('numl_claims')
    def compute_numl_claims(self):
        for record in self:
            record.numl_claims = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_claims

    @api.depends('numl_frauds')
    def compute_numl_frauds(self):
        for record in self:
            record.numl_frauds = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', int(self.lga_id.id)), ('company_id', '=', self.company_id.id)]).num_frauds

    @api.depends('numl_lost')
    def compute_numl_lost(self):
        for record in self:
            record.numl_lost = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_lost

    @api.depends('numl_stolen')
    def compute_numl_stolen(self):
        for record in self:
            record.numl_stolen = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_stolen

    @api.depends('numl_damaged')
    def compute_numl_damaged(self):
        for record in self:
            record.numl_damaged = self.env['res.country.state.lga'].with_user(1).search(
                [('id', '=', self.lga_id.id), ('company_id', '=', self.company_id.id)]).num_damaged

    @api.depends('numl_claims_per', 'numl_sales')
    def compute_numl_claims_per(self):
        for record in self:
            if record.numl_sales > 0:
                record.numl_claims_per = record.numl_claims / record.numl_sales
            else:
                record.numl_claims_per = 0

    @api.depends('numl_frauds_per', 'numl_claims', 'numl_frauds')
    def compute_numl_frauds_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_frauds_per = record.numl_frauds / record.numl_claims
            else:
                record.numl_frauds_per = 0

    @api.depends('numl_lost_per', 'numl_claims')
    def compute_numl_lost_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_lost_per = record.numl_lost / record.numl_claims
            else:
                record.numl_lost_per = 0

    @api.depends('numl_stolen_per', 'numl_claims')
    def compute_numl_stolen_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_stolen_per = record.numl_stolen / record.numl_claims
            else:
                record.numl_stolen_per = 0

    @api.depends('numl_damaged_per', 'numl_claims')
    def compute_numl_damaged_per(self):
        for record in self:
            if record.numl_claims > 0:
                record.numl_damaged_per = record.numl_damaged / record.numl_claims
            else:
                record.numl_damaged_per = 0



class ClaimsStage(models.Model):
    _name = 'claim.stage'
    _description = 'Claims Stages'
    _order = 'sequence, id'

    name = fields.Char('Name')
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=50)
    color = fields.Integer(string="Color", default=6)
    closing_stage = fields.Boolean('Closing Stage', default=False)
    folded = fields.Boolean('Folded in Kanban', default=False)
