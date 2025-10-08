import os
import time
#from air_sdk import AirApi
from air_sdk import AirApi as AirApiV1  # Imports the original SDK
from air_sdk.v2 import AirApi  # Imports the V2 SDK
#from air_sdk.v2 import AirApi
import requests
import argparse
import json
import ast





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
    AIR_NETQ = "https://api.air.netq.nvidia.com/"
# API Calls  
    air_login = f"{AIR_URL}v1/login/"
    air_sim_list = f"{AIR_URL}v1/simulation/"
    air_sim_details = f"{AIR_URL}v2/simulations/{simulation_id}/"
    netq_login = f"{NET_TS}v1/login/"
    netq_air_login = f"{AIR_NETQ}netq/auth/v1/login"
    netq_air_inventory = f"{AIR_NETQ}netq/telemetry/v1/object/inventory"
    netq_key_query = f"{AIR_NETQ}netq/user/v1/access_key"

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
    netq_username = "berkink+f05bda15@nvidia.com"
    netq_password = "Nvidia123!"

    login_data_netq = {
    "username": f"{netq_username}",
    "password": f"{netq_password}"
    }
#    login_data_netq = {
#    "username": "admin",
#    "password": "admin"
#    }
    with requests.Session() as ses_sion:
        login = ses_sion.post(netq_air_login, data=json.dumps(login_data_netq), headers=netq_ts_header)
#        print(login.__dict__)
        login_dict = login.__dict__['_content'].decode('UTF-8')
        login_dict_parsed = json.loads(login_dict)
        session_token = login_dict_parsed["access_token"]
        print(session_token)
        netq_ts_header['Authorization'] = session_token

        
#        data = ses_sion.get(netq_air_inventory, headers=netq_ts_header)
        data = ses_sion.post(netq_key_query, headers=netq_ts_header)
        key_dict = data.__dict__['_content'].decode('UTF-8')
#        print(key_dict)
#        key_dict_parsed = json.loads(key_dict)
        netq_keys = ast.literal_eval(key_dict)
        print(netq_keys)
#        session_token['access_key'] = key_dict_parsed["access_key"]
#        session_token['secret_key'] = key_dict_parsed["secret_key"]
#        print(session_token)
#       {'access_key': '3357e69b18bb8cd7686fe521da5b84b09b827e545053c1509061f4ce2ab0f3a4', 'secret_key': 'nXR9KM58zFUIMCtefqnBjHzVmSw53pBusLhDBMdQpso='}

if __name__ == '__main__':
    main()

