from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError
# from exception import UserError
import base64


class FraudInvestigation(models.Model):
    _name = 'fraud.investigation'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Fraud Investigation Case"

    name = fields.Char(string='Name', required=True, copy=False, readonly=True, index=True, default=lambda self: _('New'))
    policy_id = fields.Many2one('insurance.policy', required=True, string='Policy')
    partner_id = fields.Many2one(related='policy_id.partner_id', string='Customer', readonly=True)
    customerId = fields.Char(related='partner_id.customerId')
    claim_id = fields.Many2one('claim.details', string='Claim', store=True)
    asset_type = fields.Many2one(related='policy_id.policy_type', string='Cover Type')
    ins_investigator_id = fields.Many2one('hr.employee', string='Assigned To', help='The current owner of the case', tracking=True)
    company_id = fields.Many2one('res.company', 'Company')
    ins_employee_id = fields.Many2one(related='policy_id.ins_employee_id', string='Salesperson', help='The internal user in charge of this contact.')
    currency_id = fields.Many2one('res.currency', string='Currency', required=True, default=lambda self: self.env.user.company_id.currency_id.id)
    amount = fields.Monetary(related='policy_id.amount', string='Policy Amount')
    claim_amount = fields.Float(related='claim_id.claim_amount', string='Claim Amount')
    comments = fields.Html(related='claim_id.note_field', string='Notes')
    recommendation = fields.Html(string='FIU Recommendation')
    action = fields.Selection([('approve_claim', 'Approve Claim'), ('reject_claim', 'Reject Claim')], string='Action', tracking=True)
    state = fields.Many2one('lov.others.type', string='Status', required=False, domain="[('lov_type', '=', 'investigation_status')]", default=lambda self: self.env[
                                   'lov.others.type'].search([('name', '=', 'New'), ('lov_type', '=', 'investigation_status')], limit=1).id, tracking=True)
    stage_id = fields.Many2one('investigation.stage', string='Stage', default=lambda self: self.env['investigation.stage'].search([('name', '=', 'New')], limit=1).id, group_expand='_read_group_stage_ids')
    state_name = fields.Char(related='stage_id.name', string='State Name')
    # state_name = fields.Char(related='state.name', string='State Name')
    rejection_reason = fields.Many2one('lov.others.type', string='Reason', required=False, domain="[('lov_type', '=', 'reject_reason')]")
    fraud_report_generated = fields.Boolean(string='Fraud Report Generated', tracking=True)
    color = fields.Integer(related='stage_id.color')

    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        """
        return the stages to stage_ids
        """
        stage_ids = self.env['investigation.stage'].search([])
        return stage_ids

    def action_close_case(self):
        if not self.action or not self.recommendation:
            raise UserError('Fill in the Recommendation as well as the Action.')
        else:
            stage = self.env['investigation.stage'].search([('name', '=', 'Closed')], limit=1).id
            state = self.env['lov.others.type'].search([('name', '=', 'Closed'), ('lov_type', '=', 'investigation_status')])
            self.write({
                'stage_id': stage,
                'state': state
            })
        activity_id = self.env['mail.activity'].search(
            [('res_name', '=', self.claim_id.name), ('user_id', '=', self.env.user.id), ('activity_type_id', '=', self.env.ref('call_reports.ins_alert_fiu').id)])
        if activity_id:
            activity_id.action_feedback(feedback='Assigned')
        other_activity_ids = self.env['mail.activity'].search([('res_name', '=', self.claim_id.name), ('activity_type_id', '=', self.env.ref('call_reports.ins_alert_fiu').id)])
        other_activity_ids.unlink()

    def open_edit_popup_contact_quick_view(self):
        self.env['claim.details'].action_get_statistics()
        self.ensure_one()
        form_view_id = self.env.ref("call_reports.res_partner_quick_popup_claim_wizard").id
        return {'name': 'Recommendation & Statistics',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'contact.quick.claim.wizard',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'domain': [('claim_id', '=', self.claim_id.id)],
                'context': "{'default_claim_id': " + str(self.claim_id.id) + "}",
                }

    def action_get_global_report_attachment(self):
        try:
            if self.id:
                policy_template_name = 'call_reports.global_fraud_report'
                policy_template = self.env['ir.actions.report'].search([('report_name', '=', policy_template_name)], limit=1).id
                if policy_template:
                    pdf = self.env['ir.actions.report'].sudo()._render_qweb_pdf(policy_template, [self.id])[0]
                    pdf_name = str('Fraud Report : ') + str(self.partner_id.name) + str('.pdf')
                    data_record = base64.b64encode(pdf)
                    ir_values = {
                        'name': pdf_name,
                        'type': 'binary',
                        'datas': data_record,
                        'store_fname': data_record,
                        'res_model': 'fraud.investigation',
                        'res_id': self.id,
                        'mimetype': 'application/pdf',
                    }
                    data_id = self.env['ir.attachment'].with_user(1).create(ir_values)
                    self.write({
                        'fraud_report_generated': True
                    })
        except Exception:
            raise UserError('There is an error. Please contact support')




class CustomerFraud(models.Model):
    _name = 'customer.fraud'
    _description = 'Customer Frauds'

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    partner_id = fields.Many2one('res.partner', string='Customer', store=True)
    customerId = fields.Char()
    date_of_report = fields.Date('Report Date')
    fraud_notes = fields.Html('Notes')
    cover_type = fields.Char('Cover Type')
    cover_group = fields.Char('Cover Group')
    insurer = fields.Char('Insurer')



