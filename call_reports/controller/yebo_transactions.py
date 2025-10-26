import json
from odoo import http
from odoo.http import request, Response
from .jsonserializer import Serializables


def ensure_one_param(query_string):
    return len(query_string.split('=')) == 2

class TicketController(http.Controller):
    @http.route('/api/v3/createticket', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
        try:
            env = http.request.env
            query_params = request.httprequest.query_string.decode()
            if ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                input_record = env[model].sudo().create(input_data)
                response = {'status': True, 'data': input_record.id}
                return response
            else:
                return {'status': False, 'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while creating the ticket", "error": str(e)}

class UpdTktController(http.Controller):
    @http.route('/api/v3/updateticket', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
        try:
            env = http.request.env
            query_params = request.httprequest.query_string.decode()
            if ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                input_record = env[model].sudo().create(input_data)
                response = {'status': True, 'data': input_record.id}
                return response
            else:
                return {'status': False,
                        'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while updating the ticket", "error": str(e)}

class ClaimController(http.Controller):
    @http.route('/api/v3/createclaim', type='json', auth='none', methods=['POST'], csrf=False)
    def update_input_record(self, **put):
        try:
            env = http.request.env
            query_params = request.httprequest.query_string.decode()
            if ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                claim_created = env[model].sudo().create(input_data)
                response = {'status': True, 'data': claim_created.id}
                return response
            else:
                return {'status': False,
                        'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while creating a claim", "error": str(e)}

class UpdClaimController(http.Controller):
    @http.route('/api/v3/updateclaim', type='json', auth='none', methods=['POST'], csrf=False)
    def create_input_record(self, **post):
        try:
            env = http.request.env
            query_params = request.httprequest.query_string.decode()
            if ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                input_record = env[model].sudo().create(input_data)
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
            env = http.request.env
            query_params = request.httprequest.query_string.decode()
            if ensure_one_param(query_params):
                model = query_params.split('=')[1]
                input_data = http.request.params
                input_record = env[model].sudo().create(input_data)
                response = {'status': True, 'data': input_record.id}
                return response
            else:
                return {'status': False,
                        'message': "This endpoint takes only one parameter (model) in the query string"}
        except Exception as e:
            return {'status': False, 'message': "An error occurred while cancelling a quotation", "error": str(e)}


    
    
