# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError
from random import randint
from odoo.osv import expression

class CRMLead(models.Model):
    _inherit = 'crm.lead'

    asset_type = fields.Many2one('product.sub.type', string='Area')
    partner_id = fields.Many2one('res.partner', string='Customer', index=True, tracking=10, domain="[('company_id', '=', company_id), ('non_employee','=',True)]")
    mobile_from = fields.Char(related='partner_id.mobile', string='Mobile')
    stage_id_name = fields.Char(related='stage_id.name', string='Stage Name')
    quotation_created = fields.Boolean('Quotation Created')
    product_id = fields.Many2one('product.template', string='Cover', store=True, domain="[('product_sub_type', '=', asset_type), ('company_id', '=', company_id)]")


    def action_sale_quotations_new_ins(self):
        if not self.partner_id:
            return self.env["ir.actions.actions"]._for_xml_id("sale_crm.crm_quotation_partner_action")
        else:
            return self.action_new_quotation_ins()

    def action_new_quotation_ins(self):
        action = self.env["ir.actions.actions"]._for_xml_id("sale_crm.sale_action_quotations_new")
        action['context'] = self._prepare_opportunity_quotation_context_ins()
        action['context']['search_default_opportunity_id'] = self.id
        return action

    def action_view_sale_quotation(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("sale.action_quotations_with_onboarding")
        action['context'] = self._prepare_opportunity_quotation_context_ins()
        action['context']['search_default_draft'] = 1
        action['domain'] = expression.AND([[('opportunity_id', '=', self.id)], self._get_lead_quotation_domain()])
        quotations = self.order_ids.filtered_domain(self._get_lead_quotation_domain())
        if len(quotations) == 1:
            action['views'] = [(self.env.ref('sale.view_order_form').id, 'form')]
            action['res_id'] = quotations.id
        return action

    def action_view_sale_order(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("sale.action_orders")
        action['context'] = {
            'search_default_partner_id': self.partner_id.id,
            'default_partner_id': self.partner_id.id,
            'default_opportunity_id': self.id,
        }
        action['domain'] = expression.AND([[('opportunity_id', '=', self.id)], self._get_lead_sale_order_domain()])
        orders = self.order_ids.filtered_domain(self._get_lead_sale_order_domain())
        if len(orders) == 1:
            action['views'] = [(self.env.ref('sale.view_order_form').id, 'form')]
            action['res_id'] = orders.id
        return action

    def _get_lead_quotation_domain(self):
        return [('state', 'in', ('draft', 'sent'))]

    def _get_lead_sale_order_domain(self):
        return [('state', 'not in', ('draft', 'sent', 'cancel'))]

    def _prepare_opportunity_quotation_context_ins(self):
        self.ensure_one()
        quotation_context = {
            'default_opportunity_id': self.id,
            'default_partner_id': self.partner_id.id,
            'default_campaign_id': self.campaign_id.id,
            'default_medium_id': self.medium_id.id,
            'default_origin': self.name,
            'default_source_id': self.source_id.id,
            'default_asset_type': self.asset_type.id,
            'default_product_id_asset': self.product_id.id,
            'default_company_id': self.company_id.id or self.env.company.id,
            'default_tag_ids': [(6, 0, self.tag_ids.ids)]
        }
        if self.team_id:
            quotation_context['default_team_id'] = self.team_id.id
        if self.user_id:
            quotation_context['default_user_id'] = self.user_id.id
        self.write({
            'quotation_created': True
        })
        return quotation_context

    def _merge_get_fields_specific(self):
        fields_info = super(CrmLead, self)._merge_get_fields_specific()
        # add all the orders from all lead to merge
        fields_info['order_ids'] = lambda fname, leads: [(4, order.id) for order in leads.order_ids]
        return fields_info

    def _prepare_call_report_context_ins(self):
        self.ensure_one()
        call_report_context = {
            'default_name': self.name,
            'default_opportunity_id': self.id,
            'default_partner_id': self.partner_id.id,
            'default_asset_type': self.asset_type.id,
            'default_product_id_asset': self.product_id.id,
            'default_company_id': self.company_id.id or self.env.company.id,
            'default_ins_emp_id': self.user_id.employee_id.id,
            'default_description': self.description,
            'default_date_deadline': self.date_deadline,
            # 'default_visited_by_ids': self.user_id.employee_id.id,
            'default_visited_by_ids': [(4, self.user_id.employee_id.id)],
            'default_expected_revenue': self.expected_revenue,
            'default_probability': self.probability
        }
        # if self.user_id.employee_id:
        #     call_report_context['default_visited_by_ids'] = [(4, self.user_id.employee_id.id)]

        # if self.team_id:
        #     call_report_context['default_team_id'] = self.team_id.id
        # if self.user_id:
        #     call_report_context['default_user_id'] = self.user_id.id

        return call_report_context

    def action_new_call_report(self):
        action = self.env["ir.actions.actions"]._for_xml_id("call_reports.action_call_reports_form_only")
        action['context'] = self._prepare_call_report_context_ins()
        action['context']['search_default_opportunity_id'] = self.id
        return action

    def compute_count_call_reports(self):
        for record in self:
            record.call_report_count = self.env['call.report'].search_count(
                [('opportunity_id', '=', self.id)])

    call_report_count = fields.Integer(compute='compute_count_call_reports')

    def get_call_reports(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Call Reports',
            'view_mode': 'tree,form',
            'res_model': 'call.report',
            'domain': [('opportunity_id', '=', self.id)],
            'context': "{'create': False}"
        }

