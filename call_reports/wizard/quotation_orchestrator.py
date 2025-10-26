# -*- coding: utf-8 -*-
from odoo import api, fields, models
from odoo.exceptions import UserError
import json
from odoo import http
from odoo.http import request
from odoo.tools.safe_eval import safe_eval

class YeboAIController(http.Controller):
    @http.route('/yebo_compute_quote_price', type='http', auth="public", website=True)
# class OrchestratorCalculations(models.TransientModel):
#     _name = "orchestrator.calculations"
#     _description = "Orchestration Calculations Wizard"
    def sales_orchestrator(self, customerId, amount, product_type):
        try:
            target_products = self.env['product.template'].with_user(1).search(
                [('api_external_name', '=', product_type), ('company_id', '!=', False), ('coverId', '!=', False)])
            calculator_set = []
            for target_insurer in target_products:
                target_customer = self.env['res.partner'].with_user(1).search([('customerId', '=', customerId), ('company_id', '=', target_insurer.company_id.id)], limit=1)
                if target_customer:
                    this_products_line = []
                    rec_list = [0, 0, {'product_id': target_insurer.id,
                                       'temp_price': amount,
                                       'product_uom_qty': 1,
                                       'line_asset_type': target_insurer.product_sub_type.id,
                                       'product_uom': 1,
                                       'name': 'Name'}]
                    this_products_line.append(rec_list)
                    get_quotation = self.env['sale.order'].with_company(target_insurer.company_id).create({
                        'partner_id': target_customer.id,
                        'company_id': target_insurer.company_id.id,
                        'product_id_asset': target_insurer.id,
                        'asset_type': target_insurer.product_sub_type.id,
                        'asset_value': amount,
                        'insurance_cost': amount,
                        'order_line': this_products_line
                    })
                    if target_insurer.modelling_method_name == 'Special':
                        print('ENTERED SPECIAL STAGE')
                    else:
                        get_quotation.with_user(1).action_main_get_quote_calculator()

                    price_set = [0, 0, {
                        'company': get_quotation.company_id.companyId,
                        'product': get_quotation.product_id_asset.name,
                        'price': get_quotation.quote_amount
                    }]
                    calculator_set.append(price_set)
                    get_quotation.unlink()

            # Prepare the response
            response = {
                'customerId': customerId,
                'amount': amount,
                'product_type': product_type,
                'price_set': calculator_set,
            }

            # Return the response as JSON
            return request.make_response(json.dumps(response), headers=[('Content-Type', 'application/json')])

        except Exception as e:
            # Handle any exceptions and return an error response
            error_response = {
                'error': str(e),
            }
            return request.make_response(json.dumps(error_response), headers=[('Content-Type', 'application/json')])



