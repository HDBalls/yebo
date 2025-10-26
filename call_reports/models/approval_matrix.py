from odoo import _, api, models, fields
from odoo.exceptions import UserError


class ApprovalMatrix(models.Model):
    _name = 'approval.matrix'
    _description = 'Approval Matrix'

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    company_id = fields.Many2one('res.company', 'Company', default=lambda self: self.env.company.id)
    create_date = fields.Datetime(string='Create Date', store=True,
                                  default=fields.Datetime.now)
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    trigger_amount_0 = fields.Float('Standard Maximum Discount %')
    trigger_amount_1 = fields.Float('Further Approval to:')
    trigger_amount_2 = fields.Float('Further Approval to:')
    trigger_amount_3 = fields.Float('Further Approval to:')
    approval_type = fields.Selection(
        [('Claim', 'Claim'), ('Quotation', 'Quotation')],
        string='Approval Request Type', store=True)
    approval_group_type = fields.Char('Approval Group')
    approval_level = fields.Integer(string='Approval Levels', default="1", store=True)
    product_id = fields.Many2one('product.template', string='Product Type', store=True, required=True)
    approver_1_ids = fields.Many2many('hr.employee', 'approver_1_rel', 'employee_id', 'approver_1_id',
                                      string='Level 1 Approvers', required=True, domain=[('approver', '=', True)])
    approver_2_ids = fields.Many2many('hr.employee', 'approver_2_rel', 'employee_id', 'approver_2_id',
                                      string='Level 2 Approvers', domain=[('approver', '=', True)])
    approver_3_ids = fields.Many2many('hr.employee', 'approver_3_rel', 'employee_id', 'approver_3_id',
                                      string='Level 3 Approvers', domain=[('approver', '=', True)])
    approver_1_id = fields.Many2one('hr.employee', string='Level 1 Approver Limit')
    approver_2_id = fields.Many2one('hr.employee', string='Level 2 Approver Limit')
    approver_3_id = fields.Many2one('hr.employee', string='Level 3 Approver Limit')

    # FOR CLAIMS
    claim_amount = fields.Float(string='Claim Amount Threshold Trigger',
                                help='Any amount above this will need an approval for this type of cover.',
                                default=5000)
    claim_count = fields.Integer(string='Claims Count Threshold Trigger',
                                 help='Any number of claims above this by the same customer and within a rolling year will need an approval for the latest claim. This supersedes and is irrespective of the claim amount. This count is specific to the product',
                                 default=1)

