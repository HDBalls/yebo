import os, json, logging
import requests
from pprint import pprint
import requests
from dotenv import load_dotenv
_logger = logging.getLogger(__name__)

# Load the environment variables from the .env file
load_dotenv()
baseurl = os.getenv('CORNERSTONE_API_BASE_URL')
ybaseurl = os.getenv('YEBOAI_API_BASE_URL')


class RestAPI(object):

    def route(self, url):
        # baseurl = self.env['ir.config_parameter'].with_user(1).get_param('web.base.url')
        if url.startswith('/'):
            url = "%s%s" % (ybaseurl, url)
        return url

    def execute(self, endpoint, type="GET", data={}):
        if type == "POST":
            response = requests.post(self.route(endpoint), json=data)
        elif type == "PUT":
            response = requests.put(self.route(endpoint), json=data)
        elif type == "DELETE":
            response = requests.delete(self.route(endpoint), json=data)
        else:
            response = requests.get(self.route(endpoint))
        if response.status_code not in (200, 201):
            return {"status": False, "data": response.json()}
        else:
            return {"status": True, "data": response.json()}


class CSRestAPI(object):

    def route(self, url):
        if url.startswith('/'):
            url = "%s%s" % (baseurl, url)
        return url

    def network_calls(self, type, endpoint, data, headers):
        if type == "POST":
            response = requests.post(self.route(endpoint), json=data, headers=headers)
        elif type == "PUT":
            response = requests.put(self.route(endpoint), json=data, headers=headers)
        elif type == "DELETE":
            response = requests.delete(self.route(endpoint), json=data, headers=headers)
        else:
            response = requests.get(self.route(endpoint), headers=headers)
        return response

    def execute(self, endpoint, type="GET", token='', data={}, user=False):
        headers = {"content-type": "application/json; charset=UTF-8", 'Authorization': f'Bearer {token}'}
        response = self.network_calls(type, endpoint, data, headers)
        print("Response code ====> ", self.route(endpoint), response.content)
        if response.status_code == 401:
            if user:
                print("Insurance token has expired, requesting new token")
                login_url = f"{baseurl}/api/auth"
                print("Server testing login URL ", login_url)
                _logger.info("Server testing login URL "+ login_url)
                auth_credentials = {"username": os.getenv('CORNERSTONE_API_USERNAME'),
                                    "password": os.getenv('CORNERSTONE_API_PASSWORD')}
                _logger.info("Uath credentials  "+ str(auth_credentials))
                auth_response = requests.post(login_url, json=auth_credentials).json()
                values = {"insurance_token": auth_response['accessToken']}
                user.sudo().write(values)
                headers = {"content-type": "application/json; charset=UTF-8",
                           'Authorization': f'Bearer {auth_response["accessToken"]}'}
                response = self.network_calls(type, endpoint, data, headers)
            else:
                return {"status": False, "msg": "User is not authenticated"}

        if response.status_code == 400:
            return {"status": False, "data": response.json()}

        if response:
            if response.status_code not in (200, 201):
                return {"status": False, "data": response.json()}
            else:
                print("Raw Response ===> ", response.json())
                _logger.info("Raw Response ===> " + str(response.json()))
                return {"status": True, "data": response.json()}
        else:
            return {"status": False, "msg": "No response was reached"}