# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import base64
from odoo.exceptions import UserError


class CallReports(models.Model):
    _name = "call.report"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Call Reports for Insurance"

    name = fields.Char(string='Name', required=True, tracking=True)
    currency_id = fields.Many2one('res.currency', string='Currency',
                                  default=lambda self: self.env.user.company_id.currency_id.id)
    location = fields.Char(string='Location', tracking=True)
    summary = fields.Text(string='Call Summary', required=True)
    next_activity_id = fields.Integer()
    call_report_locked = fields.Boolean('Locked')
    visit_date = fields.Datetime(string='Visit Date')
    description = fields.Html(string='Description', required=False)
    visit_detail = fields.Html(string='Call Detail', required=False)
    outcome_of_visit = fields.Text(string='Outcome of Visit', required=False)
    disp_name = fields.Char(string='Report Name', compute='_compute_disp_name', store=True)
    partner_id = fields.Many2one('res.partner', string='Visited', required=True)
    ins_emp_id = fields.Many2one('hr.employee', string='Salesperson')
    visited_by_ids = fields.Many2many('hr.employee', string='Visited By', required=True)
    private = fields.Boolean('Private?', default=True, help='When kept as private, it means the call report will be seen only by the creator.')
    sensitive = fields.Boolean('Sensitive?', help='This means the call report might contain sensitive information and will only be seen by the employees in the distribution list.')
    distribution_list_ids = fields.Many2many('hr.employee', 'call_report_distribution_rel','id', 'distribution_list_id', string='Distribution List', help='This is the list of people that the call report will be sent to.')
    visit_type = fields.Selection([('virtual', 'Virtual'), ('phone', 'Phone'), ('email', 'EMail'), ('physical', 'Physical')], string='Visit Type')
    complete_report = fields.Boolean(string='Complete Report?')
    ref = fields.Char(string="Reference", default=lambda self: _('New'))
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.company.id)
    opportunity_id = fields.Many2one('crm.lead')
    product_id_asset = fields.Many2one('product.template', string='Cover Type')
    asset_type = fields.Many2one('product.sub.type', string='Area', required=True)
    asset_type_name = fields.Char(related='asset_type.name')
    date_deadline = fields.Datetime('Expected Closing')
    expected_revenue = fields.Float('Expected Revenue')
    probability = fields.Float('Probability')
    cc_line_mgr = fields.Boolean(string='CC Manager in Distribution', default=True)
    report_header = fields.Char()
    report_generated_by = fields.Char()

    @api.constrains('name', 'visit_date')
    def _check_location(self):
        for rec in self:
            if rec.name != '' and not rec.visit_date:
                raise ValidationError(_("Date of visit must be entered."))

    @api.depends('name')
    def _compute_disp_name(self):
        for rec in self:
            if rec.name:
                rec.disp_name = rec.name.upper()
            else:
                rec.disp_name = ''

    @api.onchange('location', 'summary', 'description', 'outcome_of_visit', 'visit_type')
    def _onchange_location_summary_description_outcome_of_visit_visit_type(self):
        if (
                self.location == '' or self.summary == '' or self.description == '' or self.outcome_of_visit == '' or self.visit_type == ''):
            self.complete_report = False
        else:
            self.complete_report = True

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['ref'] = self.env['ir.sequence'].next_by_code('call.reports')
            if not self.location:
                vals['location'] = 'Unknown'
            else:
                vals['location'] = self.location
        return super(CallReports, self).create(vals_list)

    def send_call_report_with_attachment(self):
        if self.id:
            self.write({
                'report_header': str(self.product_id_asset.name) + str(' for ') + str(self.partner_id.name)
            })
            if not self.activity_ids and self.opportunity_id.active:
                raise UserError('Please create the next activity(ies) for the opportunity or close the opportunity if Won or Lost.')
            if self.env.user.employee_id in self.distribution_list_ids:
                self.write({
                    'report_generated_by': self.env.user.employee_id.name,
                    'call_report_locked': True
                })
                report_template = self.env['ir.actions.report'].search([('report_name', '=', 'call_reports.call_reports_document')], limit=1).id
                if report_template:
                    pdf = self.env['ir.actions.report'].sudo()._render_qweb_pdf(report_template, [self.id])[0]
                    pdf_name = str(' Call Report : ') + str(self.partner_id.name) + str(' : ') + str(fields.datetime.now()) + str('.pdf')
                    # print('PDF :', pdf_name)
                    data_record = base64.b64encode(pdf)
                    ir_values = {
                        'name': pdf_name,
                        'type': 'binary',
                        'datas': data_record,
                        'store_fname': data_record,
                        'res_model': 'call.report',
                        'res_id': self.id,
                        'mimetype': 'application/pdf',
                    }
                    data_id = self.env['ir.attachment'].with_user(1).create(ir_values)
                    template_name = str('Call Report - ') + str(self.company_id.name)
                    template_id = self.env['mail.template'].search([('name', '=', template_name)], limit=1)
                    cc = False
                    if template_id:
                        if self.cc_line_mgr:
                            hr_user_manager_email = self.env['hr.employee'].with_user(1).search([('id', '=', self.ins_emp_id.id)], limit=1).parent_id.work_email
                            if hr_user_manager_email:
                                cc = hr_user_manager_email
                                admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Call Reports')], limit=1).id
                                self.env['universal.inbox'].create({
                                    'res_id': self.id,
                                    'model': 'Call Reports',
                                    'sub_status': 'For Review',
                                    # 'status': 'Assigned',
                                    'employee_id': self.ins_emp_id.parent_id.id,
                                    'inbox_admin_id': admin_id,
                                    # 'approval_type': approval_type,
                                    'description': self.name,
                                    'company_id': self.company_id.id
                                })
                        template = template_id
                        template.attachment_ids = [(6, 0, [data_id.id])]
                        attendees = self.with_user(1).get_distribution_emails()
                        email_values = {'email_to': attendees,
                                        'email_from': 'balanta@test.com',
                                        'email_cc': cc}
                        template.send_mail(self.id, email_values=email_values, force_send=True)
                        template.attachment_ids = [(3, data_id.id)]

                        # GENERATE UINBOX RECORDS
                        admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Call Reports')], limit=1).id
                        employees = self.distribution_list_ids
                        for employee in employees:
                            if not employee.id == self.env.user.employee_id.id:
                                self.env['universal.inbox'].create({
                                    'res_id': self.id,
                                    'model': 'Call Reports',
                                    'sub_status': 'For Review',
                                    # 'status': 'Assigned',
                                    'employee_id': employee.id,
                                    'inbox_admin_id': admin_id,
                                    # 'approval_type': approval_type,
                                    'description': self.name,
                                    'company_id': self.company_id.id
                                })
                    return True
            else:
                raise UserError('You are not allowed to mail this report.')

    def get_distribution_emails(self):
        self.ensure_one()
        return ",".join([e for e in self.distribution_list_ids.mapped("work_email") if e])

    def action_lock_call_report(self):
        self.write({
            'call_report_locked': True
        })

    def action_unlock_call_report(self):
        if self.env.user.employee_id.id:
            if self.env.user.employee_id in self.visited_by_ids:
                self.write({
                    'call_report_locked': False
                })
            else:
                raise UserError('You are not allowed to edit this call report.')
        else:
            raise UserError('You are not an employee.')
#


