import time
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError


class ContactQuotation(models.TransientModel):
    _name = "contact.quick.quotation.wizard"
    _description = "Quotation Wizard"

    partner_id = fields.Many2one('res.partner', 'Customer')
    partner_company_id = fields.Many2one(related='partner_id.company_id')
    kyc_completed = fields.Boolean(related='partner_id.kyc_done', string='Identity Verified?')
    age = fields.Integer(related='partner_id.age', string='Age')
    num_sales = fields.Integer(related='partner_id.sales_count', string='Number of Purchases')
    num_active_policies = fields.Integer(related='partner_id.active_insurance_count', string='Active Policies')
    total_customer_factor_progress = fields.Selection(related='partner_id.total_customer_factor_progress')
    asset_type = fields.Many2one('product.sub.type', string='Area', required=True)
    asset_type_name = fields.Char(related='asset_type.name')
    product_sub_type = fields.Many2one('product.sub.type', string='Insurance Type', required=False)
    product_id_asset = fields.Many2one('product.template', string='Cover',
                                       domain="[('product_sub_type', '=', asset_type), ('company_id', '=', partner_company_id)]")
    trip_type = fields.Many2one('lov.others.type', string='Trip Type', required=False,
                                domain="[('lov_type', '=', 'trip_type')]")
    trip_type_name = fields.Char(related='trip_type.name', string='Trip Mode')
    product_id_asset_trip = fields.Many2one('product.template', string='Cover',
                                            domain="[('product_sub_type', '=', asset_type), ('trip_type','=',trip_type), ('company_id', '=', partner_company_id)]")

    def action_continue_quotation(self):
        if self.product_id_asset_trip:
            internal_product_id = self.product_id_asset_trip
        else:
            internal_product_id = self.product_id_asset
        assets_type = internal_product_id.product_sub_type
        create_quotation = self.env['sale.order'].create({
            'partner_id': self.partner_id.id,
            'product_id_asset': self.product_id_asset.id,
            'product_id_asset_trip': self.product_id_asset_trip.id,
            'asset_type': assets_type.id,
            'product_sub_type': assets_type.id,
            'trip_type': self.trip_type.id

        })
        create_quotation.action_get_policy_attributes()
        form_view = create_quotation.product_form_view

        if not form_view:
            raise UserError('Form not found. Contact Yebo Support.')
        else:
            form_view_id = self.env.ref(form_view).id
        return {'name': 'Policy Details',
                'type': 'ir.actions.act_window',
                'view_type': 'form',
                'res_model': 'sale.order',
                'view_mode': 'form',
                'view_id': form_view_id,
                'target': 'new',
                'res_id': create_quotation.id
                }













