# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError
import base64

class NoorTakafulQuotes(models.Model):
    _inherit = 'sale.order'

    premium_value = fields.Monetary(string="Premium Value", default=0, compute='compute_cumulative_rollup_premium')
    rollup_premium = fields.Float(string="Content Value", default=0, compute='compute_calculate_rollup_premium')
    total_premium = fields.Float('Total Premium')
    num_members = fields.Integer('Members')
    already_confirmed = fields.Boolean()

    def action_group_life(self):
        members = self.sub_asset_ids
        for member in members:
            if self.record_source != 'yeboai':
                # CONVERT THE LOV IDS FOR ALL NON-YEBO.ai QUOTES
                if member.riders:
                    riders_name = member.riders_name
                else:
                    riders_name = member.riders_in

        price = self.product_id_asset.list_price
        proposed_cost = self.asset_value * (self.product_id_asset.quotation_percentage / 100)
        units = self.purchase_units
        asset_value = self.asset_value

        if self.product_id_asset.range_lines:
            get_sub_range = self.env['product.ranges'].search([('parent_product', '=', self.product_id_asset.id), ('company_id', '=', self.partner_company_id.id), ('child_name', '=', riders_name)], limit=1)
            if get_sub_range:
                proposed_cost = proposed_cost + ((get_sub_range.surcharge_percentage / 100) * self.asset_value)
        self.write({
            'quote_amount': proposed_cost * units,
            'asset_details_retrieved': True,
            'asset_value_stored': self.asset_value_stored * units
        })

        product_id_sub_assets = self.env['product.sub.assets'].search([('quotation_id', '=', self.id)])
        for product_id_sub_asset in product_id_sub_assets:
            product_id_sub_asset.write({
                'quote_retrieved': True
            })

        self.register_asset_to_partner()
        if self.record_source != 'yeboai':
            form_view = self.product_form_view
            if not form_view:
                raise UserError('Form not found. Contact Yebo Support.')
            else:
                print(form_view)
                form_view_id = self.env.ref(form_view).id
            return {'name': 'Policy Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': self.id
                    }

    @api.depends('sub_asset_ids.premium', 'sub_asset_ids.include_asset')
    def compute_calculate_rollup_premium(self):
        for record in self:
            rollup_premium = 0
            for sub_asset_id in record.sub_asset_ids:
                if sub_asset_id.include_asset:
                    rollup_premium += sub_asset_id.premium
            record.rollup_premium = rollup_premium

    @api.depends('rollup_premium')
    def compute_cumulative_rollup_premium(self):
        for record in self:
            record.write({
                'premium_value': record.rollup_premium
            })

    def action_complete_quotation(self):
        total_premium = self.premium_value + (self.premium_value * 0.0006)
        self.write({
            'total_premium': total_premium,
            'asset_details_retrieved': True,
            'num_members': len(self.sub_asset_ids)
        })

        if self.record_source != 'yeboai':
            form_view = self.product_form_view
            if not form_view:
                raise UserError('Form not found. Contact Yebo Support.')
            else:
                print(form_view)
                form_view_id = self.env.ref(form_view).id
            return {'name': 'Policy Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': self.id
                    }

    def action_quote_confirm_group(self):
        for rec in self:
            if rec.product_id_asset.maximum_insureable_value > 0:
                if rec.asset_value_stored > rec.product_id_asset.maximum_insureable_value:
                    raise UserError(str('The maximum insureable value for this cover is ₦') + str(rec.product_id_asset.maximum_insureable_value))
            if rec.sub_asset_ids:
                dependent = rec.env['res.partner']
                for sub_asset_id in rec.sub_asset_ids:
                    if sub_asset_id.full_name and not sub_asset_id.processed:
                        dependent.create({
                            'parent_id': rec.partner_id.id,
                            'name': sub_asset_id.full_name,
                            'date_of_birth': sub_asset_id.date_of_birth,
                            'member_street': sub_asset_id.street,
                            'member_street2': sub_asset_id.street2,
                            'assured_amount': sub_asset_id.asset_value,
                            'riders': sub_asset_id.riders.id,
                            'email': sub_asset_id.email_address,
                            'mobile': sub_asset_id.mobile,
                            'lga_id': sub_asset_id.lga_id.id,
                            'state_id': sub_asset_id.state_id.id,
                            'relationship_gender': sub_asset_id.relationship_gender,
                            'c_relationship': sub_asset_id.c_relationship.id,
                            'image_1920': sub_asset_id.photo_field,
                            'attachment_ids': sub_asset_id.attachment_ids,
                            'customer_occupation': sub_asset_id.member_job.id
                        })
                        sub_asset_id.write({
                            'processed': True
                        })
                        if not rec.maintain_one_purchase_unit:
                            rec.purchase_units = rec.purchase_units + 1
            rec.write({
                'quote_amount': rec.total_premium,
                'levels_of_approval': 0,
                'already_confirmed': True
            })
        this_products_line = []
        rec_list = [0, 0, {'product_id': rec.product_id_asset.id,
                           'temp_price': rec.quote_amount,
                           'product_uom_qty': rec.purchase_units,
                           'line_asset_type': rec.asset_type,
                           'product_uom': 1,
                           'name': rec.product_id_asset.name}]
        this_products_line.append(rec_list)

        so_id = self.env['sale.order'].search([('id', '=', rec.id)])
        so_id.order_line.unlink()
        so_id.write({
            'insurance_cost': rec.quote_amount,
            'quote_created': True,
            'quote_locked': True,
            'order_line': this_products_line
            })

        if rec.override_quote:
            approval_setting = self.env['approval.matrix'].search(
                [('approval_type', '=', 'Quotation'), ('product_id', '=', rec.product_id_asset.id),
                 ('company_id', '=', rec.partner_company_id.id)], limit=1)
            if approval_setting:
                if rec.discount_percentage > approval_setting.trigger_amount_0:
                    rec.write({
                        'standard_quote_amount': rec.quote_amount,
                        'levels_of_approval': approval_setting.approval_level
                    })
                    rec.action_request_approval()

        if not rec.product_id_asset.requires_underwriting or rec.underwriting_complete:
            if rec.auto_confirm_quotation and not rec.approval_requested:
                rec.action_confirm()
                rec.write({
                    'already_confirmed': True,
                    'quote_created': True
                })
                if rec.auto_create_invoice:
                    target_invoice = rec._create_invoices()
                    if rec.auto_confirm_invoice:
                        target_invoice.action_post()
        else:
            so_id.write({
                'quote_created': False
            })

    def action_validate_and_calculate_quote(self):
        for rec in self:
            # print('ENTERED')
            # print(rec.minimum_policy_duration)
            # print(rec.policy_duration)
            # print(rec.duration_type)
            age = rec.partner_id.age
            if rec.minimum_policy_duration > rec.policy_duration or rec.duration_type != 'year':
                raise UserError('The minimum policy duration is ' + str(rec.product_id_asset.minimum_policy_duration) + str(' year(s).'))
            if age > 65 or age < 18:
                raise UserError('The age of the customer is ' + str(age) + str(' and is not eligible.'))
            if rec.product_id_asset.maximum_insureable_value > 0:
                if rec.asset_value_stored > rec.product_id_asset.maximum_insureable_value:
                    raise UserError(str('The maximum insureable value for this cover is ₦') + str(rec.product_id_asset.maximum_insureable_value))

            rec.action_main_get_quote_calculator()
            if rec.record_source != 'yeboai':
                # print('OUTER NT')
                form_view = rec.product_form_view
                if not form_view:
                    raise UserError('Form not found. Contact Yebo Support.')
                else:
                    # print(form_view)
                    form_view_id = self.env.ref(form_view).id
                return {'name': 'Policy Details',
                        'type': 'ir.actions.act_window',
                        'view_type': 'form',
                        'res_model': 'sale.order',
                        'view_mode': 'form',
                        'view_id': form_view_id,
                        'target': 'new',
                        'res_id': rec.id
                        }

class CornerstoneQuotes(models.Model):
    _inherit = 'sale.order'

    coverType = fields.Selection([('COMPREHENSIVE', 'Comprehensive'), ('THIRD_PARTY_ONLY', 'Third Party Only'), ('THIRD_PARTY_FIRE_THEFT', 'Third Party Fire Theft')], default='COMPREHENSIVE')
    vehicleTypeId = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'vehicle_type')]",
                                    string='Vehicle Type')

