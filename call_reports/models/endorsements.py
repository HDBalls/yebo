# -*- coding: utf-8 -*-
#############################################################################
#
#    Plexada System Integrators
#
#    Copyright (C) 2022-TODAY Plexada System Integrators.
#    Author: Plexada System Integrators
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
import datetime
from odoo import api, fields, models, _
from datetime import date
import base64


from dateutil.relativedelta import relativedelta


class Endorsements(models.Model):
    _name = "endorsements"
    _inherit = 'mail.thread'
    _description = "Policy endorsements"

    name = fields.Char(string='Name')
    endorsement_type = fields.Selection(
        [('addition', 'Addition of more Assets'), ('reduction', 'Asset Reduction'), ('renewal', 'Renewal')], string='Type', default='renewal')
    summary = fields.Text(string='Summary', required=False)
    description = fields.Html(string='Description', required=False)
    from_date = fields.Date(string='From Date', store=True)
    insurance_id = fields.Many2one('insurance.policy', string='Insurance')
    insurance_expiry = fields.Datetime(related='insurance_id.policy_expiration')
    company_id = fields.Many2one('res.company', 'Company')
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    endorsement_amount = fields.Monetary(string='Amount', required=False)
    endorsement_comments = fields.Html('Endorsement Notes')
    duration_type = fields.Selection([('oneoff', 'One-Off'), ('days', 'Days'), ('weeks', 'Weeks'), ('months', 'Months'), ('year', 'Year')], default='year', string='Duration Type')
    policy_duration = fields.Integer(string='Endorsement Duration', required=True, default=1)
    expiration_date = fields.Date(string='Expiration Date')
    invoice_id = fields.Many2one('account.move')


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not self.insurance_id:
                vals['insurance_id'] = self.insurance_id.id
            else:
                vals['insurance_id'] = self.insurance_id
        return super(Endorsements, self).create(vals_list)

    def create_invoice_for_endorsement(self):
        for rec in self:
            rec_so_list = []
            so_line = []
            in_line = []
            rec_so_list = [0, 0, {'product_id': rec.insurance_id.policy_type.id,
                                  'price_unit': rec.endorsement_amount,
                                  'product_uom_qty': 1,
                                  'qty_invoiced': 1,
                                  'currency_id': rec.currency_id.id}]
            rec_in_list = [0, 0, {'product_id': rec.insurance_id.policy_type.id,
                                  'price_unit': rec.endorsement_amount,
                                  'quantity': 1,
                                  'currency_id': rec.currency_id.id}]
            so_line.append(rec_so_list)
            in_line.append(rec_in_list)
            out_sales_order = self.env['sale.order'].create(
                {
                    'validity_date': date.today(),
                    'date_order': rec.from_date,
                    'endorsement_comments': rec.description,
                    'require_payment': False,
                    'partner_id': rec.insurance_id.partner_id.id,
                    'currency_id': rec.currency_id.id,
                    'asset_type': rec.insurance_id.assets_type.id,
                    'product_id_asset': rec.insurance_id.policy_type.id,
                    'state': 'sale',
                    'origin': rec.insurance_id.name,
                    'invoice_status': 'invoiced',
                    'order_line': so_line
                })
            out_sales_order.write({
                'partner_id': rec.insurance_id.partner_id.id,
                'invoice_status': 'invoiced'
             })
            out_invoice = self.env['account.move'].create(
                    {
                        'move_type': 'out_invoice',
                        'date': date.today(),
                        'invoice_date': rec.from_date,
                        'ins_source': rec.insurance_id.name,
                        'state': 'draft',
                        'invoice_origin': rec.insurance_id.name,
                        'partner_id': rec.insurance_id.partner_id.id,
                        'currency_id': rec.currency_id.id,
                        'to_check': False,
                        'insurance_id': rec.insurance_id.id,
                        'ins_invoice_type': 'Endorsement',
                        'invoice_line_ids': in_line
                    })
            out_invoice.write({
                'partner_id': rec.insurance_id.partner_id.id
             })
            self.write({
                'invoice_id': out_invoice.id
            })

            if out_invoice.partner_id:
                out_invoice.action_post()
        return {
            'effect': {
                'fadeout': 'slow',
                'message': 'The invoice has been created.',
                'type': 'rainbow_man',
            }
        }

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code(
                'endorsements') or 'New'
        return super(Endorsements, self).create(vals)

    def calculate_expiry_date(self, policy, invoice):
        try:
            endorsement = self.env['endorsements'].search([('invoice_id', '=', invoice)], limit=1)
            if endorsement:
                endorsement_date = endorsement.from_date
                if endorsement.duration_type == 'days':
                    expiration_date = endorsement_date + datetime.timedelta(days=int(endorsement.policy_duration))
                elif endorsement.duration_type == 'weeks':
                    expiration_date = endorsement_date + datetime.timedelta(days=int(endorsement.policy_duration * 7))
                elif endorsement.duration_type == 'months':
                    expiration_date = endorsement_date + datetime.timedelta(days=int(endorsement.policy_duration * 30))
                elif endorsement.duration_type == 'year':
                    expiration_date = endorsement_date + datetime.timedelta(days=int(endorsement.policy_duration * 365))
                else:
                    expiration_date = False
                print('Expiration Date', expiration_date)
                get_policy = self.env['insurance.policy'].search([('id', '=', policy)])
                if get_policy:
                    get_policy.write({
                        'policy_expiration_endorsement': expiration_date,
                        'endorsement_comments': endorsement.summary
                    })
                    self.action_get_endorsement_attachment(policy)

        except Exception as e:
            error_model = self.env['exception.handling']
            log = error_model.create({
                'model': self._description,
                'employee_name': self.env.user.name,
                'record_name': self.name,
                'error_message': str(e)
            })
            # raise UserError('An error occurred while creating the policy.')
            return {'status': False, 'message': "An error occurred while creating the endorsement.",
                    "error": str(e)}



    @api.model
    def action_get_endorsement_attachment(self, policy):
        try:
            policy_id = self.env['insurance.policy'].search([('id', '=', policy)])

            policy_template_name = self.env['product.template'].search([('id', '=', policy_id.policy_type.id)])
            if policy_template_name:
                # Unlink existing policy document and regenerate
                check_existing_policys = self.env['ir.attachment'].search(
                    [('res_id', '=', policy_id.id), ('res_model', '=', 'insurance.policy')])
                for check_existing_policy in check_existing_policys:
                    check_existing_policy.unlink()
                extract = policy_template_name.policy_template
                policy_template = self.env['ir.actions.report'].search([('report_name', '=', extract)], limit=1).id
                endorsement_count = policy_id.endorsements_count
                if policy_template:
                    pdf = self.env['ir.actions.report'].sudo()._render_qweb_pdf(policy_template, [policy_id.id])[0]
                    pdf_name = str(policy_id.name) + str(' Policy : ') + str(policy_id.partner_id.name) + str(' - ') + str(endorsement_count) + str('.pdf')
                    data_record = base64.b64encode(pdf)
                    ir_values = {
                        'name': pdf_name,
                        'type': 'binary',
                        'datas': data_record,
                        'store_fname': data_record,
                        'res_model': 'insurance.policy',
                        'res_id': policy_id.id,
                        'mimetype': 'application/pdf',
                    }
                    data_id = self.env['ir.attachment'].with_user(1).create(ir_values)

                    # Send via email to customer
                    if policy_id.partner_id.email:
                        data_id_copy = data_id.copy()
                        template_name = str('Insurance Endorsement - ') + str(self.company_id.name)
                        template_id = self.env['mail.template'].search([('name', '=', template_name)], limit=1)
                        if template_id:
                            template = template_id
                            template.attachment_ids = [(6, 0, [data_id_copy.id])]
                            email_values = {'email_to': policy_id.partner_id.email,
                                            'email_from': 'balanta@test.com'}
                            template.send_mail(policy_id.id, email_values=email_values, force_send=True)
                            template.attachment_ids = [(3, data_id.id)]

                    source_record = self.env['api.inputs'].search([('policy_id', '=', self.name)])
                    if source_record:
                        source_record.write({
                            'attachments': data_record,
                            'attachment_name': pdf_name,
                            'attachment_id': data_id.id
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
            return {'status': False, 'message': "An error occurred while creating the endorsement.", "error": str(e)}
