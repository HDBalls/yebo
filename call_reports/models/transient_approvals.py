from odoo import _, api, models, fields, SUPERUSER_ID
import datetime
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta


class TransientApprovals(models.Model):
    _name = 'transient.approvals'
    _description = 'Approvals'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Name', required=True, copy=False,
                       readonly=True, index=True, default=lambda self: _('New'))
    company_id = fields.Many2one('res.company', 'Company')
    partner_id = fields.Many2one('res.partner', 'Customer')
    create_date = fields.Datetime(string='Create Date', store=True,
                                  default=fields.Datetime.now)
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    amount_for_approval = fields.Monetary('Amount')
    approval_item_id = fields.Integer('Item Id')
    so_id = fields.Many2one('sale.order', string='Quotation')
    approval_group_type = fields.Char('Approval Group')
    comments = fields.Text('Comments', tracking=True)
    change = fields.Text('Change')
    approval_level = fields.Integer('No of Levels')
    current_level = fields.Integer('Current Level', default=1)
    notes = fields.Text('Notes')
    outgoing_notes = fields.Text('Notes to Requestor')
    approval_type = fields.Selection(
        [('Claim', 'Claim'), ('Quotation', 'Quotation'), ('Policy', 'Policy')],
        string='Approval Request Type', store=True)
    approval_status = fields.Selection(
        [('Approved', 'Approved'), ('Rejected', 'Rejected'), ('Pending', 'Pending'), ('For Amendment', 'For Amendment')],
        string='Status', store=True, default='Pending', tracking=True)
    approval_sub_status = fields.Selection(
        [('Awaiting Level 1', 'Awaiting Level 1'), ('Awaiting Level 2', 'Awaiting Level 2'), ('Awaiting Level 3', 'Awaiting Level 3'), ('Approved', 'Approved'), ('Rejected', 'Rejected')],
        string='Sub Status', store=True, default='Awaiting Level 1', tracking=True)
    # approval_level = fields.Selection(
    #     [('One', 'One'), ('Two', 'Two'), ('Three', 'Three')],
    #     string='Approval Levels', store=True)
    # product_id = fields.Many2one('product.product', string='Product Type', store=True) BALANTA
    product_id = fields.Many2one('product.template', string='Product Type', store=True)
    requested_discount = fields.Float(string='Discount Requested', store=True)
    approver_ids = fields.Many2many('hr.employee', 'approver_1_rela', 'employee_id', 'approver_1_id',
                                      string='Current Approvers', required=True, domain=[('approver', '=', True)])
    approver_id = fields.Many2one('hr.employee', string='Current Approver')
    owner_id = fields.Many2one('hr.employee', string='Owner', required=False)
    owned = fields.Boolean('Owned')
    ins_employee_id = fields.Many2one('hr.employee', string='Requestor',
                                      help='The internal user in charge of this contact.')
    model_name = fields.Char()


    def action_approve_button(self):
        for record in self:
            approval_type = record.approval_type
            # CLEAN UP ACTIVITIES AND APPROVAL ITEMS
            ui_records = self.env['universal.inbox'].search([('res_id', '=', record.id), ('model', '=', 'Approvals')])
            if ui_records:
                for ui_record in ui_records:
                    ui_record.write({
                        'done': True
                    })
            so_id = self.env['sale.order'].search([('id', '=', record.so_id.id)], limit=1)
            activity_id = self.env['mail.activity'].search([('res_name', '=', so_id.name), ('user_id', '=', self.env.user.id),('activity_type_id', '=', self.env.ref('call_reports.ins_alert_discount_approval').id)])
            if activity_id:
                activity_id.action_feedback(feedback='Assigned')

            other_activity_ids = self.env['mail.activity'].search([('res_name', '=', so_id.name), ('activity_type_id', '=', self.env.ref('call_reports.ins_alert_discount_approval').id)])
            print('LEN :', (len(other_activity_ids)))
            other_activity_ids.unlink()

            print('SO NAME:', so_id)

            if self.env.user.id != record.approver_id.user_id.id:
                raise UserError('You do not have the right to approve this record.')

            if record.current_level == record.approval_level:
                record.write({
                    'approval_sub_status': 'Approved',
                    'approval_status': 'Approved'
                })
                record.action_reset_documents()

            else:
                check_matrix = self.env['approval.matrix'].search([('product_id', '=', record.product_id.id), ('approval_type', '=', record.approval_type)], limit=1)
                approval_level = check_matrix.approval_level
                print('APPROVAL LEVEL IN ELSE STATEMENT: ', approval_level)
                if record.requested_discount > check_matrix.trigger_amount_0:
                    if record.approval_sub_status == 'Awaiting Level 3':
                        print('ENTERED L 3')
                        # THIS MEANS IT IS A CANDIDATE FOR A LEVEL 3 APPROVAL
                        record.write({
                            'approval_sub_status': 'Approved',
                            'approval_status': 'Approved'
                        })
                        record.action_reset_documents()
                    if record.approval_sub_status == 'Awaiting Level 2':
                        current_level = record.current_level + 1
                        # THIS MEANS IT IS A CANDIDATE FOR A LEVEL 2 APPROVAL
                        record.approval_sub_status = 'Awaiting Level 3'
                        if check_matrix.trigger_amount_2 < record.requested_discount < check_matrix.trigger_amount_3:
                        # if record.requested_discount >= check_matrix.trigger_amount_2 and record.requested_discount < check_matrix.trigger_amount_3:
                            record.write({
                                'approval_sub_status': 'Approved',
                                'approval_status': 'Approved'
                            })
                            record.action_reset_documents()
                        else:
                            record.action_create_universal_item(approval_type, employee_id=check_matrix.approver_3_id.id, user_id=check_matrix.approver_3_id.user_id.id ,description=record.name)
                            ids = []
                            for app_1 in check_matrix.approver_3_ids:
                                print('IN L2 ELSE')
                                record.action_create_universal_item(approval_type, employee_id=app_1.id, description=record.name)
                                ids.append(app_1.id)
                            record.write({
                                'approver_ids': [(6, 0, ids)],
                                'approver_id': check_matrix.approver_3_id.id,
                                'current_level': current_level,
                                'approval_sub_status': 'Awaiting Level 3'
                            })

                    if record.approval_sub_status == 'Awaiting Level 1':
                        current_level = record.current_level + 1
                        print('ENTERED L 1')
                        # THIS MEANS IT IS A CANDIDATE FOR A LEVEL 1 APPROVAL
                        record.approval_sub_status = 'Awaiting Level 2'
                        # if record.requested_discount >= check_matrix.trigger_amount_1 and record.requested_discount < check_matrix.trigger_amount_2:
                        if check_matrix.trigger_amount_1 < record.requested_discount < check_matrix.trigger_amount_2:
                            record.write({
                                'approval_sub_status': 'Approved',
                                'approval_status': 'Approved'
                            })
                            print('IN ELSE L1 RESET')
                            record.action_reset_documents()
                        else:
                            record.action_create_universal_item(approval_type, employee_id=check_matrix.approver_2_id.id, user_id=check_matrix.approver_2_id.user_id.id ,description=record.name)
                            ids = []
                            for app_1 in check_matrix.approver_2_ids:
                                print('IN L1 ELSE')
                                record.action_create_universal_item(approval_type, employee_id=app_1.id, description=record.name)
                                ids.append(app_1.id)
                            record.write({
                                'approver_ids': [(6, 0, ids)],
                                'approver_id': check_matrix.approver_2_id.id,
                                'current_level': current_level,
                                'approval_sub_status': 'Awaiting Level 2'
                            })

                else:
                    record.write({
                        'approval_sub_status': 'Approved',
                        'approval_status': 'Approved'
                    })
                    print('OUTER ELSE RESET')
                    record.action_reset_documents()

    def action_reject_button(self):
        for record in self:
            ui_record = self.env['universal.inbox'].search([('res_id', '=', record.id), ('model', '=', 'Approvals')], limit=1)
            if ui_record:
                ui_record.write({
                    'done': True
                })
            if self.env.user.id != record.approver_id.user_id.id:
                raise UserError('You do not have the right to reject this record.')
            if record.approval_type == 'Claim':
                claim_id = self.env['claim.details'].search([('id', '=', record.approval_item_id)], limit=1)
                if claim_id:
                    claim_id.write({
                        'awaiting_approval': False
                    })

                    record.write({
                        'approval_status': 'Rejected'
                    })
            if record.approval_type == 'Quotation':
                outgoing_notes = 'REJECTION NOTES:' + '\r\n' + '\r\n' + str(record.outgoing_notes)
                quotation_id = self.env['sale.order'].search([('id', '=', record.approval_item_id)], limit=1)
                if quotation_id:
                    quotation_id.write({
                        'awaiting_approval': False,
                        'levels_of_approval': 0,
                        'incoming_notes': record.outgoing_notes,
                        'quote_created': False
                    })
                    quotation_id.action_cancel()
                    quotation_id.message_post(body=outgoing_notes)

                    record.write({
                        'approval_status': 'Rejected',
                        'approval_sub_status': 'Rejected'
                    })
            if record.approval_type == 'Policy':
                policy_id = self.env['insurance.policy'].search([('id', '=', record.approval_item_id)], limit=1)
                if policy_id:
                    policy_id.write({
                        'awaiting_approval': False
                    })

                    record.write({
                        'approval_status': 'Rejected'
                    })


    def action_approve_button_all(self):
        for record in self:
            if record.approval_status == 'Pending':
                if record.approval_type == 'Claim':
                    claim_id = self.env['claim.details'].search([('id', '=', self.approval_item_id)], limit=1)
                    if claim_id:
                        claim_id.write({
                            'awaiting_approval': False
                        })

                        self.write({
                            'approval_status': 'Approved'
                        })
                if record.approval_type == 'Quotation':
                    policy_id = self.env['sale.order'].search([('id', '=', self.approval_item_id)], limit=1)
                    if policy_id:
                        policy_id.write({
                            'awaiting_approval': False
                        })

                        self.write({
                            'approval_status': 'Approved'
                        })
                        if policy_id.auto_confirm_quotation:
                            policy_id.action_confirm()
                            if policy_id.auto_create_invoice:
                                target_invoice = policy_id._create_invoices()
                                if policy_id.auto_confirm_invoice:
                                    target_invoice.action_post()

    def action_reject_button_all(self):
        for record in self:
            if record.approval_status == 'Pending':
                if record.approval_type == 'Claim':
                    claim_id = self.env['claim.details'].search([('id', '=', self.approval_item_id)], limit=1)
                    if claim_id:
                        claim_id.write({
                            'awaiting_approval': False
                        })

                        self.write({
                            'approval_status': 'Rejected'
                        })
                if record.approval_type == 'Quotation':
                    policy_id = self.env['sale.order'].search([('id', '=', self.approval_item_id)], limit=1)
                    if policy_id:
                        policy_id.write({
                            'awaiting_approval': False
                        })

                        self.write({
                            'approval_status': 'Rejected'
                        })

            # self.company_id.approvals_awaiting = len(self.env['transient.approvals'].search(
            #     [('approval_status', '=', 'Pending'), ('company_id', '=', int(self.company_id))]))

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = (str(self.approval_type) + ' for ' + str(self.partner_id.name)) or 'New'
        return super(TransientApprovals, self).create(vals)

    def action_reset_documents(self):
        for record in self:
            if record.approval_type == 'Claim':
                claim_id = self.env['claim.details'].search([('id', '=', record.approval_item_id)], limit=1)
                if claim_id:
                    claim_id.write({
                        'awaiting_approval': False
                    })

            if record.approval_type == 'Quotation':
                quotation_id = self.env['sale.order'].search([('id', '=', record.approval_item_id)], limit=1)
                if quotation_id:
                    quotation_id.write({
                        'awaiting_approval': False,
                        'levels_of_approval': 0,
                        'incoming_notes': record.outgoing_notes
                    })

                    quotation_line = self.env['sale.order.line'].search(
                        [('order_id', '=', quotation_id.id), ('product_template_id', '=', record.product_id.id)], limit=1)
                    if quotation_line:
                        quotation_line.write({
                            'price_unit': quotation_id.discount_amount
                        })
                        if quotation_id.auto_confirm_quotation:
                            quotation_id.with_user(1).action_confirm()
                            if quotation_id.auto_create_invoice:
                                target_invoice = quotation_id.with_user(1)._create_invoices()
                                if quotation_id.auto_confirm_invoice:
                                    target_invoice.with_user(1).action_post()

            if record.approval_type == 'Policy':
                policy_id = self.env['insurance.policy'].search([('id', '=', record.approval_item_id)], limit=1)
                if policy_id:
                    policy_id.write({
                        'awaiting_approval': False
                    })


    def action_take_ownership(self):
        self.write({
            'owner_id': self.env.user.id,
            'owned': True
        })

    def action_create_universal_item(self, approval_type, employee_id, user_id, description):
        for rec in self:
            admin_id = self.env['universal.inbox.admin'].search([('model', '=', 'Approvals')], limit=1).id
            self.env['universal.inbox'].create({
                'res_id': rec.id,
                'model': 'Approvals',
                'sub_status': 'Awaiting Approval',
                'status': 'Assigned',
                'employee_id': employee_id,
                'inbox_admin_id': admin_id,
                'approval_type': approval_type,
                'description': description,
                'company_id': rec.company_id.id
            })

            rec.activity_schedule('call_reports.ins_alert_discount_approval', user_id=user_id,
                                   note=f'Discount Awaiting Approval {description}',
                                   summary='Discount awaiting approval.')








