# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
import random


# class HREmployee(models.Model):
#     _inherit = 'hr.employee'

class HREmployee(models.AbstractModel):
    _inherit = 'hr.employee.base'

    salary_type = fields.Selection(
        [('fixed', 'Fixed'), ('commission', 'Commission'), ('both', 'Both')],
        default='commission', required=True)
    color_field = fields.Integer(string='Color', store=True)
    # insurance_ids = fields.One2many('insurance.policy', 'employee_id',
    #                                 string='Last Payment On', readonly=True)
    note_field = fields.Html(string='Comment')
    department_name = fields.Char(related='department_id.name')
    job_name = fields.Char(related='job_id.name')

    # currency_id = fields.Many2one(
    #     'res.currency', string='Currency', required=True,
    #     default=lambda self: self.env.user.company_id.currency_id.id)
    # currency_id = fields.Many2one(
    #     'res.currency', string='Currency', required=True,
    #     default=lambda self: self.currency_id.id)
    approver = fields.Boolean(string='Approver')
    base_salary = fields.Float(string='Base Salary')
    last_salary_date = fields.Date(string='Last Payment On', copy=False)
    commission_rate = fields.Float(string='Commission Percentage', copy=False)
    invoice_id = fields.Many2one(
        'account.move', string='Last payment', copy=False, readonly=True)


    def action_salary_payment(self):
        if self.invoice_id:
            if self.invoice_id.state == 'draft':
                raise UserError(_("You must validate the last payment made in "
                                  "order to create a new payment"))
        amount = 0.0
        if self.base_salary == 0.0:
            raise UserError(_("Amount should be greater than zero"))
        if self.salary_type == 'fixed':
            amount = self.base_salary
        elif self.salary_type == 'commission':
            for ins in self.insurance_ids:
                if self.last_salary_date:
                    if ins.start_date > self.last_salary_date:
                        amount += (ins.commission_rate * ins.amount) / 100
        else:
            amount = self.base_salary
            for ins in self.insurance_ids:
                if ins.start_date > self.last_salary_date:
                    amount += (ins.commission_rate * ins.amount) / 100
        invoice_date = self.env['account.move'].sudo().create({
            'move_type': 'in_invoice',
            'invoice_date': fields.Date.context_today(self),
            'partner_id': self.user_id.partner_id.id,
            'invoice_user_id': self.env.user.id,
            'claim_id': self.id,
            'invoice_origin': self.name,
            'invoice_line_ids': [(0, 0, {
                'nameX': 'Invoice For Insurance Claim',
                'quantity': 1,
                'price_unit': '500',
                # 'account_id': 3,
                # 'price_unit': '500',
                'account_id': int(
                    self.with_context(with_company=self.partner_id.id).partner_id.property_account_receivable_id),
            })],
        })
        self.sudo().write({
            'invoice_id': invoice_date.id,
            'last_salary_date': fields.Date.context_today(self),
        })

    def get_default_color(self, emp_id):
        get_emp = self.env['hr.employee'].search([('id', '=', emp_id)], limit=1)
        color = int(random.randint(1, 11))
        get_emp.write({
            'color_field': color
        })

    # @api.constrains('phone')
    # def check_phone(self):
    #     """ make sure phone contains only numbers"""
    #     for rec in self:
    #         if not re.match('^[0-9]*$', rec.phone):
    #             raise ValidationError(
    #                 _('Only numbers are permitted in phone number'))


class HRUsers(models.Model):
    _inherit = 'res.users'

    demo_employee = fields.Boolean('Demo Employee')
    insurance_token = fields.Char()


