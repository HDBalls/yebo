import base64
import json
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
import requests
from odoo import models, fields, api
from .api_executor import CSRestAPI

restapi = CSRestAPI()

base_url = "http://testcipapiservices.gibsonline.com"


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
    VehicleColour = fields.Char(default='White')
    VehicleRegNo = fields.Char(default='Not Provided')
    VehicleTypeID = fields.Char(default='Bus')
    VehicleUsage = fields.Char(default='PRIVATE')
    CoverType = fields.Char(default='THIRD_PARTY_FIRE_THEFT')
    VehicleUser = fields.Char()
    VehicleUsers = fields.Char()
    policy_return = fields.Char()
    certificate_data_response = fields.Char()

    sectionID = fields.Char(string='Section ID', default='123')
    sectionSumInsured = fields.Float(string='Section Sum Insured', default=90909090)
    sectionPremium = fields.Float(string='Section Premium', default=9088)

    policy_certificate = fields.Binary('PDF File', attachment=True)
    formatted_data = []

    @api.depends('chassis_sn')
    def _compute_chassis_num(self):
        for rec in self:
            if rec.chassis_sn:
                rec.ChasisNumber = rec.chassis_sn
            else:
                rec.ChasisNumber = rec.chassis_sn


    @api.depends('manufacture_year')
    def _compute_manufacture_year(self):
        for rec in self:
            if rec.manufacture_year:
                rec.ManufactureYear = rec.manufacture_year
                rec.VehicleUser = rec.partner_id.name
                rec.VehicleUsers = rec.partner_id.name
            else:
                rec.ManufactureYear = rec.manufacture_year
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

    # VehicleUser = fields.Many2one('res.partner')

    def get_json_payload(self):
        fields_to_extract = [
            'ChasisNumber',
            'CoverType',
            'EngineNumber',
            'ManufactureYear',
            'NumberOfSeats',
            'VehicleColour',
            'VehicleRegNo',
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
            self.formatted_data.append(field_object)
        print('ENTERED JSON SECTION DATA')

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
            "sections": [{"fields": self.formatted_data, "sectionID": self.sectionID,
                          "sectionSumInsured": self.asset_value, "sectionPremium": self.amount}],

        }

        print("Policy Payload ===> ", data)
        return data

    """Method added by Emmanuel 31st August"""

    def create_insurance_policy(self):
        print('ENTERED CREATE CORNERSTONE POLICY')

        input_data = self.get_json_payload()
        print("\n\nParams", input_data, self.env.user.insurance_token, self.env.user)
        response = restapi.execute('/api/policies',
                                   type='POST',
                                   token=self.env.user.insurance_token,
                                   data=input_data,
                                   user=self.env.user
                                   )
        policy_no = response.get('data').get('policyNo')
        print('POLICY NUMBER : ', policy_no)
        ins_partner_id = response.get('data').get('customerID')
        certificate_data_response = self.get_policy_certificate(policy_no)
        if certificate_data_response:
            self.policy_certificate = certificate_data_response.content
            self.write({
                'policy_return': policy_no,
                'policy_certificate': base64.b64encode(self.policy_certificate)
            })
            self.partner_id.write({
                'ins_partner_id': ins_partner_id
            })
        else:
            print(f"Could not get policy certificate for {policy_no}")
        return response

    def get_policy_certificate(self, policy_return):
        try:
            url = f"{base_url}/api/utilities/fetch/certificate?policyNo={policy_return}&email={self.partner_id.email}"
            headers = {
                'Authorization': f"Bearer {self.env.user.insurance_token}"
            }

            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                return response
            return False

        except Exception as e:
            pass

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
        print('ENTERED NOK DATA')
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


