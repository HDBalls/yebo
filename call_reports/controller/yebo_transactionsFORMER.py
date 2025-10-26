import json
from odoo import http
from odoo.http import request, Response
from .jsonserializer import Serializables

class TransactionController(http.Controller):
    @http.route('/api/v3/createticket', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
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
            return {'status': False, 'message': "An error occurred while creating the ticket", "error": str(e)}

    @http.route('/api/v3/updateticket', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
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
            return {'status': False, 'message': "An error occurred while updating the ticket", "error": str(e)}

    @http.route('/api/v3/createclaim', type='json', auth='none', methods=['POST'], csrf=False)
    def update_input_record(self, **put):
        try:
            query_params = request.httprequest.query_string.decode()
            if self.ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                claim_created = request.env[model].sudo().create(input_data)
                response = {'status': True, 'data': claim_created.id}
                return response
            else:
                return {'status': False,
                        'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while creating a claim", "error": str(e)}

    @http.route('/api/v3/updateclaim', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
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
            return {'status': False, 'message': "An error occurred while updating a claim", "error": str(e)}

    @http.route('/api/v3/cancelquotation', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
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
            return {'status': False, 'message': "An error occurred while cancelling a quotation", "error": str(e)}

    

    def ensure_one_param(self, query_string):
        return len(query_string.split('=')) == 2
    
    
