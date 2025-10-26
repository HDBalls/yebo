# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError


class UniversalInbox(models.Model):
    _name = 'universal.inbox'
    _description = 'Universal Inbox'

    res_id = fields.Integer('Item Id')
    model = fields.Char('Model')
    status = fields.Char('Status')
    sub_status = fields.Char('Sub Status')
    description = fields.Char('Description')
    approval_type = fields.Char()
    employee_id = fields.Many2one('hr.employee', string='Employee')
    company_id = fields.Many2one('res.company', 'Company')
    inbox_admin_id = fields.Many2one('universal.inbox.admin')
    icon_char = fields.Char(related='inbox_admin_id.icon')
    icon = fields.Char('Icon')

    done = fields.Boolean()

    def action_navigate_record(self):
        for rec in self:
            form_view = self.env['universal.inbox.admin'].with_user(1).search([('model', '=', self.model)], limit=1).form_view
            model = self.env['universal.inbox.admin'].with_user(1).search([('model', '=', self.model)], limit=1).model_internal
            if rec.model == 'Call Reports':
                rec.write({
                    'done': True
                })
            if not form_view:
                raise UserError('There is no form. Contact Support')
            else:
                form_view_id = self.env.ref(form_view).id
                return {'name': 'Details',
                        'type': 'ir.actions.act_window',
                        'view_type': 'form',
                        'res_model': model,
                        'view_mode': 'form',
                        'view_id': form_view_id,
                        'res_id': int(rec.res_id)
                        }

    def action_take_ownership(self):
        for record in self:
            if record.model == 'Claims':
                target = self.env['claim.details'].with_user(1).search([('id', '=', record.res_id)], limit=1)
                target.write({
                    'ins_employee_id_claim': self.env.user.employee_id.id
                })
                record.write({
                    'done': True
                })
            if record.model == 'Tickets':
                target = self.env['help.ticket'].with_user(1).search([('id', '=', record.res_id)], limit=1)
                target.write({
                    'ins_employee_id': self.env.user.employee_id.id
                })
                record.write({
                    'done': True
                })
            if record.model == 'Leads':
                target = self.env['crm.lead'].with_user(1).search([('id', '=', record.res_id)], limit=1)
                target.write({
                    'user_id': self.env.user.id
                })
                record.write({
                    'done': True
                })
            if record.model == 'Investigations':
                target = self.env['fraud.investigation'].with_user(1).search([('id', '=', record.res_id)], limit=1)
                target.write({
                    'ins_investigator_id': self.env.user.employee_id.id
                })
                record.write({
                    'done': True
                })

        return


class UniversalInboxAdmin(models.Model):
    _name = 'universal.inbox.admin'
    _description = 'Universal Inbox Administration'

    model_internal = fields.Char('Model Internal')
    model = fields.Char('Model')
    form_view = fields.Char('Form View')
    icon = fields.Char('Icon')
