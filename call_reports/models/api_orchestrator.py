import time
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from .api_executor import RestAPI
from pprint import pprint


class GetDetailsForAPI(models.TransientModel):
    _name = "api.orchestrator"
    _description = "Gets values back for API Calls"

    currency_id = fields.Many2one('res.currency', 'Currency', default=lambda self: self.env.company.currency_id.id,
                                  required=True)
    partner_id = fields.Many2one('res.partner', string='Customer')
    lga_id = fields.Many2one(related='partner_id.lga_id', string='LGA')
    lga_id_id = fields.Integer(related='partner_id.lga_id.id', string='LGA ID')
    product_id = fields.Many2one('product_template', string='Product')
    company_id = fields.Many2one('res.company', string='Company')
    companyId = fields.Char('External Company Id')
    coverId = fields.Char('External Product Id')
    asset_value = fields.Float('Asset Value')

    def action_get_api_quote(self):
        self.ensure_one()
        restapi = RestAPI()
        data_object = self.build_restapi_data_quote()
        response = restapi.execute(data_object['URL'], type=data_object['METHOD'], data=data_object['data'])
        # print("API RESPONSE ----> ", response)
        print("API RESPONSE ----> ", response.get('data'))
        if 'create_cover' in data_object['URL']:
            data = {"coverId": response.get('data').get('coverId')}
            self.write(data)

        if 'get_quote' in data_object['URL']:
            data = {"quoteId": response.get('data').get('coverId')}
            self.write(data)

        else:
            # 'create_company' in data_object['URL']
            data = {"companyId": response.get('data').get('companyId')}
            self.write(data)

    def build_restapi_data_quote(self) -> dict:
        return {"data": {"name": self.quote_amount, "quoteId": self.external_quote_id},
                "URL": "/api/v1/get_quote",
                "METHOD": 'POST'}

    def create_quotation(self):
        internal_company_id = self.env['res.company'].search([('companyId', '=', self.companyId)]).id
        internal_product_id = self.env['product.template'].search([('coverId', '=', self.coverId)]).id
        internal_partner_id = self.env['res.partner'].search([('customerId', '=', self.customerId)]).id
        if internal_company_id and internal_product_id and internal_product_id:
            create_quotation = self.env['sale.order'].sudo().create({
                'partner_id': internal_partner_id,
                'company_id': internal_company_id,
                'product_id_asset': internal_product_id,
                'asset_value': self.asset_value,
            })
            create_quotation.action_main_get_quote_calculator()
            return create_quotation.quote_amount
            quote_amount = create_quotation.quote_amount
        print(quote_amount)


