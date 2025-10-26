from odoo import _, api, models, fields, SUPERUSER_ID
import json
import datetime
import base64
import io
from odoo.exceptions import UserError
from odoo.addons.muk_rest.tools.common import parse_exception
from odoo.tools import ustr, config, date_utils
from odoo.http import Response
from dateutil.relativedelta import relativedelta
from .api_executor import RestAPI
from pprint import pprint


class ApiInputs(models.Model):
    _name = 'api.inputs'
    _description = 'API Inputs'

    unique_id = fields.Char('Unique Id', required=True)
    module_name = fields.Char('Module Name')
    template_name = fields.Char('Report Template')
    customerId = fields.Char('Customer API Id')
    companyId = fields.Char('Company API Id', required=True)
    coverId = fields.Char('Cover Id')
    purchaseId = fields.Char('Purchase Id')
    productId = fields.Char('Product Id')
    policy_type = fields.Many2one('product.template', string='Policy Type', store=True)
    record_source = fields.Char('Record Source', default='yeboai', store=True)
    attachments = fields.Binary('Attachments')
    attachment_id = fields.Char('Attachment Id')
    back_record = fields.Integer()
    attachment_name = fields.Char('Attachment Name')
    attachment_string = fields.Text('Attachment String')
    error_message = fields.Text('Error Message')
    update_comments = fields.Char('Update Comments')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.user.company_id.currency_id.id)
    record_operation = fields.Selection([('create_quotation', 'Create Quotation'), ('get_price', 'Get Price'), ('create_lead', 'Create Lead'), ('create_customer', 'Create Customer'), ('update_customer', 'Update Customer'), ('create_ticket', 'Create Ticket'), ('update_ticket', 'Update Ticket'), ('create_claim', 'Create Claim'), ('update_claim', 'Update Claim'), ('create_payment', 'Create Payment'), ('cancel_quotation', 'Cancel Quotation')], required=True, string='Operation')

# PROSPECT FIELDS
    prsp_name = fields.Char('Prospect Name')
    prsp_email = fields.Char('Prospect Email')
    prsp_mobile = fields.Char('Prospect Mobile')
    prsp_street = fields.Char('Prospect Street')
    prsp_street2 = fields.Char('Prospect Street2')
    prsp_city = fields.Char('Prospect City')
    prsp_state = fields.Char('Prospect State')
    prsp_lga = fields.Char('Prospect LGA')
    prsp_title = fields.Char('Prospect Title')
    prsp_company = fields.Char('Prospect Company')
    prsp_kyc_done = fields.Char('Prospect KYC Done')
    prsp_nin = fields.Char('Prospect NIN', store=True)
    prsp_bvn = fields.Char('Prospect BVN')
    prsp_dl = fields.Char('Prospect DL')
    prsp_dob = fields.Date('Prospect DoB')
    prsp_id_type = fields.Char('Prospect ID Type')
    prsp_id_expiry = fields.Date('Prospect ID Expiry Date')

# HELPDESK FIELDS
    helpdesk_area = fields.Char('Area')
    helpdesk_request_type = fields.Char('Request Type')
    helpdesk_product_type = fields.Char('Product Type')
    helpdesk_id = fields.Char('Helpdesk Id')
    helpdesk_title = fields.Char('Helpdesk Title')
    helpdesk_description = fields.Char('Helpdesk Description')



# CLAIMS
    claim_policy_number = fields.Char('Claim Policy Number')
    claim_incident_date = fields.Date('Claim Incident Date')
    claim_incident_type = fields.Many2one('lov.others.type', domain="[('lov_type', '=', 'incident_type')]",
                                          string='Claim Incident Type')
    claim_incident_category = fields.Char('Claim Incident Type')
    claim_amount = fields.Float('Claim Amount')
    claim_incident_occurred = fields.Text('Claim Incident Occurred')
    claim_incident_description = fields.Char('Claim Incident Description')
    claim_id = fields.Char('Claim Id')

# QUOTATIONS
    quotation_insure_amount = fields.Float('Quotation Asset Amount')
    quotation_id = fields.Char('Quotation Id')
    quotation_amount = fields.Float('Quote')
    quotation_purchase_units = fields.Integer('Purchase Units', default=1)
    sub_attribute = fields.Char('Sub Attribute')
    riders = fields.Char('Riders')
    travel_length = fields.Char('Travel Length')
    trip_direction_name = fields.Char('Direction')
    trip_travellers_name = fields.Char('Travellers')
    trip_scope_period_name = fields.Char('Travel Duration')
    trip_scope_class_name = fields.Char('Class')
    trip_scope_sub_class_name = fields.Char('Sub Class')
    trip_scope_destination_name = fields.Char('Destination')
    lead_product_type = fields.Char('Lead Product Type')
    lead_description = fields.Html('Lead Description')

    # VEHICLES
    #   Fields specific to Vehicles
    vehicle_brand_name = fields.Char(string='Brand Name')
    vehicle_model_name = fields.Char(string='Model')
    vehicle_type_name = fields.Char(string='Vehicle Type')
    vehicle_usage = fields.Char(string='Vehicle Usage')
    license_plate = fields.Char('License Plate')
    vin_sn = fields.Char()
    chassis_sn = fields.Char()
    manufacture_year = fields.Char(string='Year of Manufacture')

    #   Fields specific to Gadgets
    gadget_manufacturer_name = fields.Char()
    gadget_type_name = fields.Char()
    gadget_serial_number = fields.Char('Serial Number/IMEI',
                                       help='For a phone, this should be the IMEI number. For other gadgets, this should be the device serial number. You can get this by dialing *#06#',
                                       copy=False)

# PAYMENTS
    payment_amount = fields.Float('Payment Amount')
    policy_duration = fields.Integer('Policy Duration')
    policy_duration_type = fields.Selection([('oneoff', 'One-Off'), ('days', 'Days'), ('weeks', 'Weeks'), ('months', 'Months'), ('year', 'Year')], default='year', string='Duration Type')
    policy_id = fields.Char('Policy Id')

    def action_send_parameters(self):
        self.ensure_one()
        restapi = RestAPI()
        data_object = self.build_restapi_data()
        print(data_object)
        response = restapi.execute(data_object['URL'], type=data_object['METHOD'], data=data_object['data'])
        print("API RESPONSE ----> ", response.get('data'))

    def build_restapi_data(self) -> dict:
        return {"data": {"custId": self.customerId, "purchaseId": int(self.purchaseId), "policy_url": self.attachment_string},
                "URL": "/api/v1/set_policy_url",
                "METHOD": 'POST'
                }


    @api.model
    def action_encode_file(self):
        if self.id:
            # pdf = self.env['ir.actions.report'].sudo()._render_qweb_pdf('sale.action_report_saleorder', [self.id])[0]
            pdf = self.bin_attachment.encode()
            # pdf_name = str(self.product_sub_type.name) + str(' Insurance : ') + str(self.partner_id.name) + str('.pdf')
            pdf_name = 'Balanta'
            data_record = base64.b64encode(pdf)
            ir_values = {
                'name': pdf_name,
                'type': 'binary',
                'datas': data_record,
                'store_fname': data_record,
                'res_model': 'sale.order',
                'res_id': int(87),
                'mimetype': 'application/pdf',
            }

            data_id = self.env['ir.attachment'].with_user(1).create(ir_values)
            print('FILE ENCODED')
            print(data_id.id)
            return True

    @api.model
    def action_decode_file_test(self):
        file_data = io.BytesIO()
        print(str('START LOOP: '))
        file_data = self.env['ir.attachment'].search([('id', '=', int(1313))]).datas
        print(str('HOLDER: ') + str(len(file_data)))
        # print(base64.b64encode(file_data))
        holder = base64.b64encode(file_data)
        print(holder)
        self.write({
            'attachment_string': holder
        })
        # self.attachment_string = base64.b64encode(file_data)
        # print(len(self.attachment_string))
        # print(str('ATTACHMENT FOUND: ') + str(attachment))
        # if attachment:
        #     print(str('ENTERED LOOP: '))
        #     binary_file_data = attachment.read()
        #     print(str('READ BINARY FILE: '))
        #     decoded_data = base64.b64encode(binary_file_data)
        #     print(str('LEN DECODED_DATA: ') + str(len(decoded_data)))
        #     out_decoded_data = decoded_data.decode('utf-8')
        #     print(str('LEN OUTDECODED: ') + str(len(out_decoded_data)))
        #     self.write({
        #         'attachment_string': out_decoded_data
        #     })

    #
    # def ustr_sql(self, decoded_data):
    #     out_decoded_data = ustr(decoded_data, errors='replace').replace("\x00", "\uFFFD")
    #     print('FILE INSIDE')
    #     print(len(out_decoded_data))
    #     print(len(decoded_data))
    #     self.write({
    #         'bin_attachment': out_decoded_data
    #     })
    #     return


