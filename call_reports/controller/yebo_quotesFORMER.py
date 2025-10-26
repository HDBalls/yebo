import json
from odoo import http
from odoo.http import request, Response
from .jsonserializer import Serializables

def ensure_one_param(query_string):
    return len(query_string.split('=')) == 2

class GetPriceController(http.Controller):
    
    @http.route('/api/v3/quotes/price/createquotation', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
        # Extract the input data from the POST request
        try:
            query_params = request.httprequest.query_string.decode()
            if ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                price = request.env[model].sudo().create(input_data)
                response = {'status': True, 'data': price.id}
                return response
            else:
                return {'status': False, 'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False,'message':"An error occurred while performing operation", "error": str(e)}

    
class PaymentController(http.Controller):

    @http.route('/api/v3/quotes/payment/create', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
        # Extract the input data from the POST request
        try:
            query_params = request.httprequest.query_string.decode()
            if ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                payment = request.env[model].sudo().create(input_data)
                response = {'status': True, 'data': payment.id}
                return response
            else:
                return {'status': False, 'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while creating payment", "error": str(e)}
    

class YeboAIQuoteController(http.Controller):
    @http.route('/compute_quote_prices', type='http', auth='public', website=True)
    def sales_orchestrator(self, customerId, amount, coverId):
        try:
            env = http.request.env # ALWAYS USE THIS IN CONTROLLER INSTEAD OF self.env sir

            # target_products = env['product.template'].sudo().search(
            #     [('api_external_name', '=', product_type), ('company_id', '!=', False), ('coverId', '!=', False)])
            calculator_set = []
            target_products = env['product.template'].sudo().search(
                [('coverId', '=', coverId), ('company_id', '!=', False), ('coverId', '!=', False)])

            for target_insurer in target_products:
                target_product = target_insurer.name
                target_customer = env['res.partner'].sudo().search([('customerId', '=', customerId), ('company_id', '=', target_insurer.company_id.id)], limit=1)
                if target_customer:
                    this_products_line = []
                    rec_list = [0, 0, {'product_id': target_insurer.id,
                                       'temp_price': amount,
                                       'product_uom_qty': 1,
                                       'line_asset_type': target_insurer.product_sub_type.id,
                                       'product_uom': 1,
                                       'name': 'Name'}]
                    this_products_line.append(rec_list)
                    get_quotation = env['sale.order'].sudo().with_company(target_insurer.company_id).create({
                        'partner_id': target_customer.id,
                        'company_id': target_insurer.company_id.id,
                        'product_id_asset': target_insurer.id,
                        'asset_type': target_insurer.product_sub_type.id,
                        'asset_value': amount,
                        'discard_registration': True,
                        'insurance_cost': amount,
                        'order_line': this_products_line
                    })
                    if target_insurer.modelling_method_name == 'Special':
                        print('ENTERED SPECIAL STAGE')
                    else:
                        get_quotation.with_user(1).action_main_get_quote_calculator()

                    price_set = [0, 0, {
                        'company': get_quotation.company_id.name,
                        'companyId': get_quotation.company_id.companyId,
                        'coverId': get_quotation.product_id_asset.coverId,
                        'cover': target_product,
                        'price': get_quotation.quote_amount
                    }]

                    calculator_set.append(price_set)
                    get_quotation.unlink()
            # Prepare the response
            response = {
                'customerId': customerId,
                'amount': amount,
                'coverId': coverId,
                'price_set': calculator_set,
            }

            # Return the response as JSON
            return http.request.make_response(json.dumps(response), headers=[('Content-Type', 'application/json')])

        except Exception as e:
            # Handle any exceptions and return an error response
            error_response = {
                'error': str(e),
            }
            return http.request.make_response(json.dumps(error_response), headers=[('Content-Type', 'application/json')])

    
    
    
