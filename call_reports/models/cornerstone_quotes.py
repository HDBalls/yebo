# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError
import base64

class CornerstoneQuotes(models.Model):
    _inherit = 'sale.order'

    def action_cornerstone_vehicle(self):
        if self.product_id_asset.modelling_method_name == 'Fixed':
            units = self.purchase_units
            proposed_cost = (self.product_id_asset.list_price * units * self.policy_duration * int(self.product_id_asset.payment_schedule))
            self.write({
                'quote_amount': proposed_cost,
                'asset_details_retrieved': True,
                'asset_value_stored': self.asset_value_stored * units
            })
        if self.product_id_asset.modelling_method_name == 'Percentage':
            units = self.purchase_units
            proposed_cost = (self.asset_value * units * self.policy_duration * (self.product_id_asset.quotation_percentage/100))
            self.write({
                'quote_amount': proposed_cost,
                'asset_details_retrieved': True,
                'asset_value_stored': self.asset_value_stored * units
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







