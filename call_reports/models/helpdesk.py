# -*- coding: utf-8 -*-
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2022-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    You can modify it under the terms of the GNU LESSER
#    GENERAL PUBLIC LICENSE (LGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU LESSER GENERAL PUBLIC LICENSE (LGPL v3) for more details.
#
#    You should have received a copy of the GNU LESSER GENERAL PUBLIC LICENSE
#    (LGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
import logging
import datetime
from odoo import models, fields, api, _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

PRIORITIES = [
    ('0', 'Very Low'),
    ('1', 'Low'),
    ('2', 'Normal'),
    ('3', 'High'),
    ('4', 'Very High')]

TYPES = [
    ('complaints', 'Complaints'),
    ('requests', 'Requests'),
    ('enquiries', 'Enquiries')]

AREAS = [
    ('claims', 'Claims'),
    ('policies', 'Policies')]

SUBSTATUS = [
    ('in_progress', 'In Progress'),
    ('customer_update', 'Customer Update'),
    ('awaiting_customer', 'Awaiting Customer')]

class HelpDeskTicket(models.Model):
    _name = 'help.ticket'
    _description = 'Helpdesk Ticket'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char('Name', default=lambda self: self.env['ir.sequence'].
                       next_by_code('help.ticket') or _('New'))
    customer_id = fields.Many2one('res.partner', string='Name')
    customer_company_id = fields.Many2one(related='customer_id.company_id')
    customer_name = fields.Char('Name')
    contact_type = fields.Selection(
        [('prospect', 'PROSPECT'), ('customer', 'CUSTOMER')],
        required=True, default='customer')
    subject = fields.Text('Subject', required=True)
    ins_employee_id = fields.Many2one('hr.employee', string='Owner',
                                      help='The ticket owner.')
    ins_creator_id = fields.Many2one('res.users', string='Created By',
                                      help='The ticket owner.')
    description = fields.Html('Description')
    email = fields.Char(related='customer_id.email', string='Email')
    phone = fields.Char(related='customer_id.mobile', string='Mobile')
    prospect_email = fields.Char(string='Email')
    prospect_phone = fields.Char(string='Mobile')
    area = fields.Selection(AREAS, required=True, default='policies')
    product_sub_type = fields.Many2one('product.sub.type', string='Cover Type', required=False)
    request_type = fields.Selection(TYPES, required=True, string='Ticket Type')
    company_id = fields.Many2one('res.company', 'Company')
    policy_id = fields.Many2one('insurance.policy', 'Policy')
    assets_type = fields.Many2one(related='policy_id.assets_type')
    policy_id_count = fields.Integer('Policy Count', compute='partner_policy_count')
    claim_number = fields.Char('Claim Reference')
    action_status = fields.Char('Action Status')
    claim_id = fields.Many2one('claim.details', 'Claim')
    claim_id_count = fields.Integer('Claim Count', compute='partner_claim_count')
    person_name = fields.Char('Person Name', compute='full_person_name')
    ins_product_id = fields.Many2one('product.template', string='Cover', store=True)

    team_id = fields.Many2one('help.team', string='Helpdesk Team')
    product_id = fields.Many2one('product.template', string='Product')
    project_id = fields.Many2one('project.project', string='Project',
                                 readonly=False,
                                 related='team_id.project_id', store=True)

    priority = fields.Selection(PRIORITIES, default='1')
    sub_status = fields.Selection(SUBSTATUS, default='in_progress', string='Status')
    stage_id = fields.Many2one('ticket.stage', string='Stage',
                               default=lambda self: self.env[
                                   'ticket.stage'].search(
                                   [('name', '=', 'Assigned')], limit=1).id,
                               tracking=True,
                               group_expand='_read_group_stage_ids')

    cost = fields.Float('Cost per hour')
    service_product_id = fields.Many2one('product.template',
                                         string='Service Product',
                                         domain=[
                                             ('detailed_type', '=', 'service')])
    start_date = fields.Datetime('Start Date', default=fields.Datetime.now, readonly=True)
    end_date = fields.Date(string='End Date')
    ticket_end_date = fields.Datetime(string='End Date', compute='_compute_ticket_close_time', store=True)
    public_ticket = fields.Boolean(string="Public Ticket")
    invoice_ids = fields.Many2many('account.move', string='Invoices',
                                   store=True)
    task_ids = fields.Many2many('project.task', string='Tasks')
    color = fields.Integer(string="Color", default=6)

    def _default_show_create_task(self):
        return self.env['ir.config_parameter'].sudo().get_param(
            'call_reports.show_create_task')

    show_create_task = fields.Boolean(string="Create a Task",
                                      default=_default_show_create_task,
                                      compute='_compute_show_create_task')
    create_task = fields.Boolean(string="Create Task", readonly=False,
                                 related='team_id.create_task', store=True)
    billable = fields.Boolean(string="Billable", default=False)
    lead_created = fields.Boolean(string='Lead Created')
    claim_created = fields.Boolean(string='Claim Created')

    def _compute_show_create_task(self):
        show_create_task = self._default_show_create_task()
        for record in self:
            record.show_create_task = show_create_task

    def default_stage_id(self):
        # Search your stage
        return self.env['ticket.stage'].search(
            [('name', '=', 'Assigned')], limit=1).id


    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        """
        return the stages to stage_ids
        """
        stage_ids = self.env['ticket.stage'].search([])
        return stage_ids

    @api.model_create_multi
    def create(self, vals_list):
        # vals_list['partner_id'] = active_id

        return super(HelpDeskTicket, self).create(vals_list)

    def write(self, vals):
        result = super(HelpDeskTicket, self).write(vals)
        return result

    def create_invoice(self):
        tasks = self.env['project.task'].search(
            [('project_id', '=', self.project_id.id),
             ('ticket_id', '=', self.id)]).filtered(
            lambda line: line.ticket_billed == False)

        if not tasks:
            raise UserError('No Tasks to Bill')

        total = sum(x.effective_hours for x in tasks if x.effective_hours > 0)

        invoice_no = self.env['ir.sequence'].next_by_code(
            'ticket.invoice')
        move = self.env['account.move'].create([
            {
                'name': invoice_no,
                'move_type': 'out_invoice',
                'partner_id': self.customer_id.id,
                'ticket_id': self.id,
                'date': fields.Date.today(),
                'invoice_date': fields.Date.today(),
                'invoice_line_ids': [(0, 0,
                                      {'product_id': self.service_product_id.id,
                                       'name': self.service_product_id.name,
                                       'quantity': total,
                                       'product_uom_id': self.service_product_id.uom_id.id,
                                       'price_unit': self.cost if self.cost else self.service_product_id.lst_price,
                                       'account_id': self.service_product_id.categ_id.property_account_income_categ_id.id,
                                       })],
            }, ])
        for task in tasks:
            task.ticket_billed = True
        return {
            'view_type': 'form',
            'res_model': 'account.move',
            'res_id': move.id,
            'view_id': False,
            'view_mode': 'form',
            'type': 'ir.actions.act_window'

        }

    def create_tasks(self):
        task_id = self.env['project.task'].create({
            'name': self.name + '-' + self.subject,
            'project_id': self.project_id.id,
            'company_id': self.env.company.id,
            'ticket_id': self.id,
        })
        self.write({
            'task_ids': [(4, task_id.id)]
        })

        return {
            'name': 'Tasks',
            'res_model': 'project.task',
            'view_id': False,
            'res_id': task_id.id,
            'view_mode': 'form',
            'type': 'ir.actions.act_window',
            'target': 'new',
        }

    def open_tasks(self):
        return {
            'name': 'Tasks',
            'domain': [('ticket_id', '=', self.id)],
            'res_model': 'project.task',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }

    def open_invoices(self):
        return {
            'name': 'Invoice',
            'domain': [('ticket_id', '=', self.id)],
            'res_model': 'account.move',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }

    @api.depends('stage_id')
    def _compute_ticket_close_time(self):
        for rec in self:
            today = fields.Datetime.now()
            rec.write({
                'color': rec.stage_id.id
            })
            if rec.stage_id.name == 'Done' or rec.stage_id.name == 'Cancelled':
                if rec.ins_employee_id:
                    rec.ticket_end_date = today
                else:
                    raise UserError('You have to assign ownership before working the ticket.')
            else:
                rec.ticket_end_date = ''

    def action_create_lead(self):
        for rec in self:
            if not rec.description:
                description = rec.subject
            else:
                description = rec.subject + '\r\n' + '\r\n' + ('DETAIL : ') + '\r\n' + rec.description
            if self.contact_type == 'prospect':
                if not rec.customer_name:
                    raise UserError('The name must be provided.')
                if not rec.prospect_email and not rec.prospect_phone:
                    raise UserError('Either the mobile or email must be populated for further communication.')
                prospect = self.env['res.partner']
                tags = self.env['res.partner.category'].search([('name', '=', 'Prospect')], limit=1)
                ids = []
                for tag in tags:
                    ids.append(tag.id)
                prospect.create({
                    'name': rec.customer_name,
                    'email': rec.prospect_email,
                    'mobile': rec.prospect_phone,
                    'prospect': True,
                    'category_id': [(6, 0, ids)]
                })

                prospect_id = self.env['res.partner'].search([('name', '=', rec.customer_name), ('email', '=', rec.prospect_email), ('mobile', '=', rec.prospect_phone)], limit=1)

                lead = self.env['crm.lead']
                product = self.env['product.template'].search([('name', '=', rec.ins_product_id.name), ('company_id', '=', rec.company_id.id)], limit=1)
                lead_name = (str(prospect_id.name) + str('s opportunity : ') + str(self.product_sub_type.name) + str(' Insurance')).replace('False', '')
                lead.create({
                    'partner_id': prospect_id.id,
                    'name': lead_name,
                    'asset_type': self.product_sub_type.id,
                    'product_id': product.id,
                    'description': description,
                    'user_id': False
                })
                lead.write({
                    'user_id': False
                })
            else:
                if not rec.customer_id:
                    raise UserError('The name must be provided.')
                lead = self.env['crm.lead']
                product = self.env['product.template'].search([('name', '=', rec.ins_product_id.name), ('company_id', '=', rec.company_id.id)], limit=1)
                lead_name = (str(rec.customer_id.name) + str('s opportunity : ') + str(self.product_sub_type.name) + str(' Insurance')).replace('False', '')
                lead.create({
                    'partner_id': rec.customer_id.id,
                    'name': lead_name,
                    'asset_type': self.product_sub_type.id,
                    'description': description,
                    'product_id': product.id
                })
            rec.write({
                'lead_created': True,
                'stage_id': int(4)
            })

    @api.depends('policy_id')
    def partner_policy_count(self):
        for record in self:
            policy_count = self.env['insurance.policy'].search_count([('partner_id', '=', record.customer_id.id)])
            record.write({
                'policy_id_count': policy_count
            })

    @api.depends('claim_id')
    def partner_claim_count(self):
        for record in self:
            claim_count = self.env['claim.details'].search_count([('partner_id', '=', record.customer_id.id)])
            record.write({
                'claim_id_count': claim_count
            })

    @api.depends('customer_name', 'customer_id')
    def full_person_name(self):
        for record in self:
            if record.contact_type == 'prospect':
                record.write({
                    'person_name': record.customer_name
                })
            else:
                record.write({
                    'person_name': record.customer_id.name
                })

    def open_quick_popup_claim_quick_view(self):
        self.ensure_one()
        form_view_id = self.env.ref("call_reports.cc_quick_claim_details_view_form").id
        return {'name': 'Claim Status',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'claim.details',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'res_id': self.claim_id.id,
                # 'domain': [('claim_id', '=', self.claim_id.id)],
                # 'context': "{'default_claim_id': " + str(self.claim_id.id) + "}",
                }
    def open_quick_popup_policy_quick_view(self):
        self.ensure_one()
        form_view_id = self.env.ref("call_reports.insurance_details_view_form").id
        return {'name': 'Policy Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'insurance.policy',
                'view_mode': 'form',
                'view_id': form_view_id,
                'res_id': self.policy_id.id
                }

    def action_create_claim_details(self):
        ctx = self.env['claim.details']
        model = ctx.create({
            'insurance_id': self.policy_id.id,
            # 'ins_employee_id': self.ins_employee_id.id,
            'ins_employee_id_claim': self.env.user.employee_id.id,
            'partner_id': self.customer_id,
            'sr_id': self.id,
            'company_id': self.customer_id.company_id.id,
            'employee_id': self.ins_creator_id.employee_id.id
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

class StageTicket(models.Model):
    _name = 'ticket.stage'
    _description = 'Ticket Stage'
    _order = 'sequence, id'

    name = fields.Char('Name')
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=50)
    closing_stage = fields.Boolean('Closing Stage', default=False)
    folded = fields.Boolean('Folded in Kanban', default=False)


class Tasks(models.Model):
    _inherit = 'project.task'

    ticket_billed = fields.Boolean('Billed', default=False)


class HelpDeskTeam(models.Model):
    _name = 'help.team'
    _description = 'Helpdesk Team'

    name = fields.Char('Name')
    company_id = fields.Many2one('res.company', 'Company')
    member_ids = fields.Many2many('hr.employee', string='Members')
    email = fields.Char('Email')
    project_id = fields.Many2one('project.project', string='Project')
    create_task = fields.Boolean(string="Create Task")
