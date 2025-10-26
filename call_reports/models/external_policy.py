import base64
import requests
import logging
from datetime import datetime, date
from odoo import models, fields, api
from .api_executor import CSRestAPI
_logger = logging.getLogger(__name__)

restapi = CSRestAPI()
base_url = "https://testcipapiservices.gibsonline.com"
formatted_data = []


class InsurancePolicyCS(models.Model):
    _inherit = 'insurance.policy'

    """Below added by Eko"""
    businessSource = fields.Selection([('BROKER', 'BROKER')], string='Business Source', default='BROKER')
    # fxCurrency = fields.Char(string='Currency')
    fxRate = fields.Float(string='Exchange Rate', default=1)
    agentID = fields.Char(string='Agent ID')
    paymentAccountID = fields.Char(string='Payment Account ID')
    paymentReferenceID = fields.Char(string='Payment Reference ID', default='TRX899999990000')
    subChannelID = fields.Char(string='Sub Channel ID', default=None)

    # #Last edited 30th October 2023 by Emmanuel
    ChasisNumber = fields.Char(compute='_compute_chassis_num')
    EngineNumber = fields.Char(default='Not Provided')
    NumberOfSeats = fields.Char(default='2')
    BranchLocation = fields.Char(default='Head Office')
    # BusinessSource = fields.Char(default='BROKER')
    VehicleColour = fields.Char(default='White')
    VehicleRegNo = fields.Char(default='Not Provided')
    VehicleTypeID = fields.Char(default='JEEP')
    VehicleUsage = fields.Char(default='PRIVATE')
    CoverType = fields.Char(default='THIRD_PARTY_ONLY')
    VehicleMake = fields.Char(compute='_compute_brand_name')
    VehicleModel = fields.Char(compute='_compute_model_name')
    VehicleUser = fields.Char()
    VehicleUsers = fields.Char()
    policy_return = fields.Char()
    certificate_data_response = fields.Char()

    sectionID = fields.Char(string='Section ID', default='123')
    sectionSumInsured = fields.Float(string='Section Sum Insured', default=90909090)
    sectionPremium = fields.Float(string='Section Premium', default=9088)

    policy_certificate = fields.Binary('PDF File', attachment=True)

    @api.depends('chassis_sn')
    def _compute_chassis_num(self):
        for rec in self:
            if rec.chassis_sn:
                rec.ChasisNumber = rec.chassis_sn
            else:
                rec.ChasisNumber = 'WWD6474854859865'


    @api.depends('vehicle_brand_name')
    def _compute_brand_name(self):
        for rec in self:
            if rec.vehicle_brand_name:
                rec.VehicleMake = rec.vehicle_brand_name
            else:
                rec.VehicleMake = 'UNKNOWN'


    @api.depends('vehicle_model_name')
    def _compute_model_name(self):
        for rec in self:
            if rec.vehicle_model_name:
                rec.VehicleModel = rec.vehicle_model_name
            else:
                rec.VehicleModel = 'UNKNOWN'


    @api.depends('manufacture_year')
    def _compute_manufacture_year(self):
        for rec in self:
            if rec.manufacture_year:
                rec.ManufactureYear = rec.manufacture_year
                rec.VehicleUser = rec.partner_id.name
                rec.VehicleUsers = rec.partner_id.name
            else:
                rec.ManufactureYear = '2020'
                rec.VehicleUser = rec.partner_id.name
                rec.VehicleUsers = rec.partner_id.name

    ManufactureYear = fields.Char(compute='_compute_manufacture_year')

    @api.depends('partner_id')
    def _compute_vehicle_user(self):
        for rec in self:
            if rec.partner_id:
                rec.VehicleUser = rec.partner_id.id
                rec.VehicleUsers = rec.partner_id.name
            else:
                rec.VehicleUser = False
                rec.VehicleUsers = None

    VehicleUsers = fields.Char()

    def get_json_payload(self):
        formatted_data = []
        
        fields_to_extract = [
            'ChasisNumber',
            'CoverType',
            'EngineNumber',
            'ManufactureYear',
            'NumberOfSeats',
            'VehicleColour',
            'VehicleRegNo',
            'VehicleMake',
            'VehicleModel',
            'VehicleTypeID',
            'VehicleUsage',
            'VehicleUser'
        ]

        for field_name in fields_to_extract:
            field_value = self[field_name]
            field_object = {
                'code': field_name,
                'value': field_value,
            }
            formatted_data.append(field_object)

        end_date = None
        today_date = str(datetime.strptime(str(date.today()), "%Y-%m-%d"))[0:10]
        if self.policy_expiration:
            end_date = str(self.policy_expiration)[0:10]
        data = {
            "startDate": today_date,
            "endDate": end_date,
            "businessSource": self.businessSource,
            "fxCurrency": self.partner_id.currency_id.name,
            "fxRate": self.fxRate,
            "agentID": self.partner_id.company_id.broker_id,
            "paymentAccountID": self.partner_id.company_id.payment_account_id,
            "paymentReferenceID": self.paymentReferenceID,
            "productID": self.policy_type.productId,
            "subChannelID": None,
            "insured": self.get_insured_data(),
            "sections": [{"fields": formatted_data, "sectionID": self.sectionID,
                          "sectionSumInsured": self.asset_value, "sectionPremium": self.amount}],

        }

        _logger.info("Policy Payload " + str(data))

        return data

    """Method added by Emmanuel 2nd Feb 2024"""
    
    def get_user_by_login(self,login):
        query = f"SELECT id FROM res_users WHERE login = '{login}'"
        self._cr.execute(query)
        user_data = self._cr.dictfetchone()
        
        if user_data:
            user = self.env['res.users'].sudo().browse(user_data['id'])
            return user
        else:
            return None
    
    """Method added by Emmanuel 31st August"""
    def create_insurance_policy(self):
        
        input_data = self.get_json_payload()
        _logger.info("Params" + str(input_data)+"   "+str(self.get_user_by_login('admin').insurance_token)+"   "+ str(self.env.user))
        response = restapi.execute('/api/policies',
                                   type='POST',
                                   token=self.get_user_by_login('admin').insurance_token,
                                   data=input_data,
                                   user=self.get_user_by_login('admin')
                                   )
        _logger.info(response)
        
        policy_no = response.get('data').get('policyNo')
        _logger.info("Returned Policy Number " + str(policy_no))
        ins_partner_id = response.get('data').get('customerID')
        certificate_data_response = self.get_policy_certificate(policy_no)

        if type(certificate_data_response) != int:
            self.policy_certificate = certificate_data_response.content
            self.write({
                'policy_return': policy_no,
                'policy_certificate': base64.b64encode(self.policy_certificate)
            })
            self.partner_id.write({
                'ins_partner_id': ins_partner_id
            })
        else:
            _logger.info(f"Could not get policy certificate for {policy_no}")
        return response

    def get_policy_certificate(self, policy_return):
        try:
            # url = f"{base_url}/api/utilities/fetch/certificate?policyNo={policy_return}&email={self.partner_id.email}"
            url = f"{base_url}/api/utilities/fetch/certificate?policyNo={policy_return}"
            headers = {
                'Authorization': f"Bearer {self.get_user_by_login('admin').insurance_token}"
            }
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response
            return response.status_code

        except Exception as e:
            print(f"Error occurred while fetching policy certificate ==> {str(e)}")

    def get_insured_data(self):
        print('ENTERED INSURED DATA')
        id_type = 'NOT_AVAILABLE'
        other_name = None
        orgRegNumber = self.partner_id.company_registration
        orgRegDate = str(self.partner_id.company_registration_date)
        if not self.partner_id.company_registration:
            orgRegNumber = None
        if not self.partner_id.company_registration_date:
            orgRegDate = None
        if self.partner_id.id_type == 'NationalIDCard':
            id_type = 'NATIONAL_ID_CARD'
        if self.partner_id.id_type == 'DriversLicence':
            id_type = 'DRIVERS_LICENSE'
        if self.partner_id.id_type == 'Passport':
            id_type = 'PASSPORT'
        if self.partner_id.other_name:
            other_name = self.partner_id.other_name

        insured_data = {
            "title": self.partner_id.title.name,
            "lastName": self.partner_id.last_name,
            "firstName": self.partner_id.first_name,
            "otherName": other_name,
            "gender": self.partner_id.relationship_gender,
            "email": self.partner_id.email,
            "address": self.partner_id.full_address,
            "phoneLine1": self.partner_id.mobile,
            "phoneLine2": self.partner_id.mobile,
            "isOrg": self.partner_id.is_company,
            "orgRegNumber": orgRegNumber,
            "orgRegDate": orgRegDate,
            "orgName": self.partner_id.name,
            "taxIdNumber": self.partner_id.tax_id,
            "cityLGA": self.partner_id.lga_id.name,
            "stateID": self.partner_id.state_id.name,
            "nationality": self.partner_id.nationality.name,
            "dateOfBirth": str(self.partner_id.date_of_birth),
            "kycType": id_type,
            "kycNumber": self.partner_id.bvn,
            "kycIssueDate": str(self.partner_id.id_issue_date),
            "kycExpiryDate": str(self.partner_id.id_expiry_date),
            "nextOfKin": self.get_json_data_nok(),
        }
        return insured_data

    def get_json_data_nok(self):
        other_name = None
        if self.partner_id.nok_ids.nok_other_names:
            other_name = self.partner_id.nok_ids.nok_other_names
        next_of_kin_data = {
            "title": self.partner_id.nok_ids.nok_title,
            "lastName": self.partner_id.nok_ids.nok_surname,
            "firstName": self.partner_id.nok_ids.nok_first_name,
            "otherName": other_name,
            "gender": self.partner_id.nok_ids.nok_gender,
            "email": self.partner_id.nok_ids.nok_email,
            "address": self.partner_id.nok_ids.nok_address,
            "phoneLine1": self.partner_id.nok_ids.nok_phone
        }
        return next_of_kin_data


class InsuranceSection(models.Model):
    _name = 'insurance.section'

    sectionID = fields.Char(string='Section ID', default='123')
    sectionSumInsured = fields.Float(string='Section Sum Insured')
    sectionPremium = fields.Float(string='Section Premium')

    policy = fields.Many2one('insurance.policy', string='Policy')

    # _fields = fields.One2many('insurance.section.field', 'section', string='Fields')
    # rates = fields.One2many('insurance.section.rate', 'section', string='Rates')
    # smIs = fields.One2many('insurance.section.smi', 'section', string='SM Is')

    def get_json_data(self):
        print('ENTERED SECTION DATA')
        section_data = {
            "sectionID": self.sectionID,
            "sectionSumInsured": self.sectionSumInsured,
            "sectionPremium": self.sectionPremium,
        }

        fields_data = []
        for field in self._fields:
            fields_data.append(field.get_json_data())
        section_data["fields"] = fields_data

        return section_data


