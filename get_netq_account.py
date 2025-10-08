import os
import time
#from air_sdk import AirApi
from air_sdk import AirApi as AirApiV1  # Imports the original SDK
from air_sdk.v2 import AirApi  # Imports the V2 SDK
#from air_sdk.v2 import AirApi
import requests
import argparse
import json





def main():

    parser = argparse.ArgumentParser()
    parser.add_argument('--username', type=str, help='Enter username')
    parser.add_argument('--api_key', type=str, help="Enter API key")
    parser.add_argument('--air_env', type=str, help="INTERNAL or EXTERNAL AIR environment")
    parser.add_argument('--simulation_id', type=str, help="Simulation UUID of the simulation")
    args = parser.parse_args()
    if args.username:
          USER = args.username
    if args.api_key:
          API_TOKEN = args.api_key
    if args.air_env:
          AIR_ENV = args.air_env
    if args.simulation_id:
          simulation_id = args.simulation_id
    if (AIR_ENV == "EXTERNAL") or (AIR_ENV == "INTERNAL"):
        if AIR_ENV == "EXTERNAL":
            org_id = '1846b260-0612-4f58-a64e-3bc519b11866'
            AIR_URL = 'https://air.nvidia.com/api/'
        if AIR_ENV == "INTERNAL":
            org_id = '7c8c6acf-dff6-4a8b-aa50-6d85e0abd471'
            AIR_URL = 'https://air-inside.nvidia.com/api/'
    NET_TS = "https://192.168.200.250:32708/"
#    NET_TS = "http://192.168.200.250:8080/"
    AIR_NETQ = "https://api.192.168.200.250.netq.nvidia.com:443/"
# API Calls  
    air_login = f"{AIR_URL}v1/login/"
    air_sim_list = f"{AIR_URL}v1/simulation/"
    air_sim_details = f"{AIR_URL}v2/simulations/{simulation_id}/"
    netq_login = f"{NET_TS}v1/login/"
    netq_air_login = f"{AIR_NETQ}netq/auth/v1/login/"
    netq_key_query = f"{AIR_NETQ}netq/user/v1/access_key/"

#    air = AirApi(api_url=AIR_URL, username=USER, password=API_TOKEN,)
#    air.client.default_read_timeout = 240


    login_data = {
    "username": f"{USER}",
    "password": f"{API_TOKEN}"
    }
    

    header = {'Content-Type': 'application/json; charset=UTF-8'}
    list_header = {"accept" : "application/json"}
    netq_ts_header = {'Accept': 'application/json', 'Content-Type': 'application/json'}

    with requests.Session() as s:  
        login = s.post(air_login, data=json.dumps(login_data), headers=header)
        sim_details = s.get(air_sim_details, headers=list_header)
#        b = s.get(air_sim_list, headers=list_header)
#        c = s.get(air_marketplace_url, headers=list_header)
#        response_market = s.post(air_marketplace_url, data=json.dumps(marketplace_data), headers=header)

#    print(login.__dict__)
#    print(sim_details.__dict__)
    sim_dict = sim_details.__dict__['_content'].decode('UTF-8')
    sim_dict = json.loads(sim_dict)
    netq_username = sim_dict["netq_username"]
    netq_password = sim_dict["netq_password"]

    print(netq_username)
    print(netq_password)

    login_data_netq = {
    "username": f"{netq_username}",
    "password": f"{netq_password}"
    }
#    login_data_netq = {
#    "username": "admin",
#    "password": "admin"
#    }
    with requests.Session() as s:
        login = s.post(netq_air_login, data=json.dumps(login_data_netq), headers=netq_ts_header, verify=False)
        print(login.__dict__)
        data = s.get(netq_key_query, headers=netq_ts_header, verify=False)
        print(data)

if __name__ == '__main__':
    main()

#{"cloned":false,"created":"2025-09-23T14:38:34.559778Z","documentation":null,"expires":true,"expires_at":"2025-10-07T14:38:34.553997Z","id":"c122c5cb-e84a-4e1c-82df-da29bcf4d030","metadata":null,"modified":"2025-09-25T13:50:06.240903Z","node_count":23,"netq_auto_enabled":false,"netq_username":"berkink+c122c5cb@nvidia.com","netq_password":"Ur#2#wto","oob_auto_enabled":true,"organization":"7c8c6acf-dff6-4a8b-aa50-6d85e0abd471","organization_name":"BCM Development","owner":"berkink@nvidia.com","sleep":true,"sleep_at":"2025-09-25T17:29:53.753689Z","state":"LOADED","title":"BCM RCP SPC-X 1.3","write_ok":true}

#curl -X POST "https://192.168.200.250:32708/netq/auth/v1/login" -H "accept: application/json" -H "Content-Type: application/json" -d "{ \"username\": \"berkink+c122c5cb@nvidia.com\", \"password\": \"Ur#2#wto\"}" --insecure

#curl -X POST "https://192.168.200.250:443/netq/auth/v1/login" -H "accept: application/json" -H "Content-Type: application/json" -d "{ \"username\": \"berkink+c122c5cb@nvidia.com\", \"password\": \"Ur#2#wto\"}"
