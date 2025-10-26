import time
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError


class TripInsurance(models.TransientModel):
    _name = "trip.insurance.wizard"
    _description = "Trip Insurance Wizard"

    description = fields.Html('Description')
    asset_value = fields.Float('Asset Value')
    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    include_asset = fields.Boolean(string='Included', default=True)
    # partner_id = fields.Many2one('res.partner', string='Customer')
    # product_id_sub_asset = fields.Many2one('product.product', string='Content',
    #                                        domain="[('sub_asset', '=', True), ('sub_asset_type', '=', 'Trip')]")
    # product_sub_asset_form = fields.Char(related='product_id_sub_asset.form_view')
    # product_sub_asset_name = fields.Char(related='product_id_sub_asset.name')
    # product_sub_asset_terms = fields.Html(related='product_id_sub_asset.terms')
    # sub_asset = fields.Boolean(related='product_id_sub_asset.sub_asset')
    # sub_asset_type = fields.Selection(related='product_id_sub_asset.sub_asset_type')

    sub_asset_id = fields.Many2one('product.sub.assets', string='Quotation')
    sub_asset_id_name = fields.Char(related='sub_asset_id.product_sub_asset_name')
    sub_asset_id_terms = fields.Html(related='sub_asset_id.product_sub_asset_terms')
    sub_asset_id_form = fields.Char(related='sub_asset_id.product_sub_asset_form')
    sub_asset_id_quotation_id = fields.Many2one(related='sub_asset_id.quotation_id')
    # company_id = fields.Many2one('res.company', string='Company', store=True)

    def action_write_trip_details(self):
        if self.asset_value < 1 and self.include_asset:
            raise UserError('If to be included, the value of the insured asset must be more than ₦0.00')
        self.sub_asset_id.write({
            'asset_value': self.asset_value,
            'description': self.description,
            'include_asset': self.include_asset

        })
        # form_view = 'call_reports.insurance_details_trip_insurance_popup_form'
        form_view = self.sub_asset_id_form
        if not form_view:
            raise UserError('There is no form. Contact Support')
        else:
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Policy Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': int(self.sub_asset_id_quotation_id)
                    }

    def action_cancel_trip_details(self):
        form_view = self.sub_asset_id_form
        if not form_view:
            raise UserError('There is no form. Contact Support')
        else:
            form_view_id = self.env.ref(form_view).id
            return {'name': 'Policy Details',
                    'type': 'ir.actions.act_window',
                    'view_type': 'form',
                    'res_model': 'sale.order',
                    'view_mode': 'form',
                    'view_id': form_view_id,
                    'target': 'new',
                    'res_id': int(self.sub_asset_id_quotation_id)
                    }









