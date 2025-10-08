import os
import time
from air_sdk import AirApi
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
    parser.add_argument('--node', type=str, help="Node name to RESET e.g. 'leaf-su00-r0' / use 'all' for all nodes in the topology")
    args = parser.parse_args()
    if args.username:
          USER = args.username
    if args.api_key:
          API_TOKEN = args.api_key
    if args.air_env:
          AIR_ENV = args.air_env
    if args.simulation_id:
          simulation_id = args.simulation_id
    if args.node:
          node_name = args.node
    if (AIR_ENV == "EXTERNAL") or (AIR_ENV == "INTERNAL"):
        if AIR_ENV == "EXTERNAL":
            org_id = '1846b260-0612-4f58-a64e-3bc519b11866'
            AIR_URL = 'https://air.nvidia.com/api/'
        if AIR_ENV == "INTERNAL":
            org_id = '7c8c6acf-dff6-4a8b-aa50-6d85e0abd471'
            AIR_URL = 'https://air-inside.nvidia.com/api/'

    air = AirApi(api_url=AIR_URL, username=USER, password=API_TOKEN,)
    air.client.default_read_timeout = 240

    air_nodes = air.simulation_nodes.list(simulation=simulation_id)
#    print(air_nodes)
    for simnode in air_nodes:
        if simnode.name == 'bcm-headnode0' or simnode.name == 'oob-mgmt-switch' or simnode.name == 'oob-mgmt-server':
            continue
        else:
#            print(simnode.name)
            if node_name == simnode.name:
                print(f"{node_name} will be rebooted...")
                node = air.simulation_nodes.list(name=simnode.name, simulation=simulation_id).pop()
                node.control(action='reset')
            if node_name == "all":
                print(f"{simnode.name} will be rebooted...")
                node = air.simulation_nodes.list(name=simnode.name, simulation=simulation_id).pop()
                node.control(action='reset')
            


#    bcm_headnode0 = air.simulation_nodes.list(name='bcm-headnode0', simulation=simulation).pop()
#    simulation_node.control(action='reset')
#    OOB_NODE = get_simulation_node(air, simulation.id, "oob-mgmt-server")

if __name__ == '__main__':
    main()

