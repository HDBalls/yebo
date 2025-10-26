import json
from odoo import http
from odoo.http import request, Response
from .jsonserializer import Serializables

class CustomerController(http.Controller):
    
    @http.route('/api/v3/createcustomer', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
        # Extract the input data from the POST request
        try:
            query_params = request.httprequest.query_string.decode()
            if self.ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                input_record = request.env[model].sudo().create(input_data)
                response = {'status': True, 'data': input_record.id}
                return response
            else:
                return {'status': False, 'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occured while creating customer", "error": str(e)}

    @http.route('/api/v3/updatecustomer', type='json', auth='none', methods=['POST'], csrf=False)
    def update_input_record(self, **put):
        print('METHOD CALLED.')
        # Extract the input data from the PUT request
        try:
            query_params = request.httprequest.query_string.decode()
            if self.ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                customer_for_update = request.env[model].sudo().create(input_data)
                response = {'status': True, 'data': customer_for_update.id}
                return response
            else:
                return {'status': False,
                        'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while updating customer", "error": str(e)}

    @http.route('/api/v3/createlead', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
        # Extract the input data from the POST request
        try:
            query_params = request.httprequest.query_string.decode()
            if self.ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                input_record = request.env[model].sudo().create(input_data)
                response = {'status': True, 'data': input_record.id}
                return response
            else:
                return {'status': False,
                        'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while creating a lead", "error": str(e)}



    def ensure_one_param(self, query_string):
        return len(query_string.split('=')) == 2
    
    
