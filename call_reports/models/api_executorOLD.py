import json
from pprint import pprint
import requests

baseurl = 'https://dev.yeboinsure.com'


class RestAPI(object):
    def route(self, url):
        if url.startswith('/'):
            url = "%s%s" % (baseurl, url)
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
