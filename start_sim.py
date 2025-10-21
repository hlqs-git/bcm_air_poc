import os
import sys
import json
import argparse
import time
from air_sdk import AirApi as AirApi
from air_sdk.v2 import AirApi as AirApiV2
from datetime import datetime, timedelta
import requests
import ast
import re


def drop_file_with_file_executor(node, src_filename, target_filename, post_cmd):
    data = {}

    fd = open(src_filename, "r")
    if fd.mode == 'r':
        file_str = fd.read()

    data[target_filename] = file_str
    data["post_cmd"] = post_cmd

    # debugging
    #print(f'{src_filename} instruction data is:')
    #print(data)

    send_file_executor_instruction(node, data)

# don't call this one
def send_file_executor_instruction(node, data):
    try:
        node.create_instructions(data=json.dumps(data), executor='file')
        #print(f'created instruction for: {node}')
    except:
        print(f'Error while creating instruction for: {node}')
        raise

# pass in air api object, simlation id string, string of the node name
def get_simulation_node(air, sim_id, nodestr):
    try: # get simulation node
        simulation_node = air.simulation_nodes.list(simulation=sim_id, name=nodestr)
        if len(simulation_node) > 1:
            print (f'More than one simulation node returned by sim_id and name {nodestr}')
            sys.exit(1)
        #print(simulation_node)
        simulation_node = simulation_node[0]
    except:
        print(f'Unexpected error while getting the simulation-node for {simulation_node}')
        raise

    return simulation_node

user_data_filePath = 'user-data.txt'
meta_data_filePath = 'meta-data.txt'
name_simulation = f"BCM RCP SPC-X 1.3"
expires = "true"
sleep = "false"
#expires_at = get_time_delta(48)
ZTP_FILE = "ztp_generated.sh"
#network_config_filePath = 'network-config.txt'
#dot_file_path = 'test-bcm.dot'
#air = AirApi(api_url=AIR_EXT_URL_PATH, username=USER, password=API_TOKEN_EXT,)
DIAGRAM_URL = f"https://raw.githubusercontent.com/berkink-nvidia-com/bcm-ansible-installer/refs/heads/main/bcm-air-poc.svg?token=GHSAT0AAAAAADCAII5PIM6ZB55GIJKZLFGWZ7YX2KQ"
DOC_URL = f"https://raw.githubusercontent.com/berkink-nvidia-com/bcm-ansible-installer/refs/heads/main/README_AIR_LAB.md?token=GHSAT0AAAAAADCAII5PRSMBVQOXL3WUZJI4Z7YXZKQ"


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument('--username', type=str, help='Enter username')
    parser.add_argument('--api_key', type=str, help="Enter API key")
    parser.add_argument('--air_env', type=str, help="INTERNAL or EXTERNAL AIR environment")
    parser.add_argument('--dot_file', type=str, help="dot file to create the topology")
    args = parser.parse_args()
    if args.username:
          USER = args.username
    if args.api_key:
          API_TOKEN = args.api_key
    if args.air_env:
          AIR_ENV = args.air_env
    if args.dot_file:
          dot_file_path = args.dot_file
    if (AIR_ENV == "EXTERNAL") or (AIR_ENV == "INTERNAL"):
        if AIR_ENV == "EXTERNAL":
            org_id = '1846b260-0612-4f58-a64e-3bc519b11866'
            AIR_URL = 'https://air.nvidia.com/api/'
        if AIR_ENV == "INTERNAL":
            org_id = '7c8c6acf-dff6-4a8b-aa50-6d85e0abd471'
            AIR_URL = 'https://air-inside.nvidia.com/api/'

    air_v1 = AirApi(api_url=AIR_URL, username=USER, password=API_TOKEN,)
    air_v2 = AirApiV2(api_url=AIR_URL, username=USER, password=API_TOKEN,)
    air_v1.client.default_read_timeout = 240
    air_v2.client.default_read_timeout = 240
    
    with open(ZTP_FILE, "r+") as file:
      ztp_contents = file.read()

    extension = dot_file_path.split(".")
    extension = extension[1]
    print(extension)

    try:
      #simulation = air.simulations.create(topology_data=dot_file_path, organization=org_id, ztp_script=ztp_contents, start=False)
        if extension == "dot":
            simulation = air_v1.simulations.create(
                topology_data=dot_file_path, 
                name=name_simulation, 
                start=False, 
                sleep=sleep, 
                expires=expires, 
                title=name_simulation, 
                organization=org_id, 
                ztp_script=ztp_contents,
                )
            simulation.topology.update(
                diagram_url=DIAGRAM_URL, 
                documentation=DOC_URL
                )
            simulation.topology.refresh()
            simulation_id = simulation.id
            bcm_headnode0 = air_v1.simulation_nodes.list(name='bcm-headnode0', simulation=simulation_id).pop()
            OOB_NODE = get_simulation_node(air_v1, simulation_id, "oob-mgmt-server")

            for config in air_v1.user_configs.list():
                if config.organization.id == org_id:
    #        print(config)
                    config.delete()
            with open(user_data_filePath, "r+") as yaml_file1:
                file_contents1 = yaml_file1.read()
    #    print(file_contents1)
            sim_node_shared_userdata = air_v1.user_configs.create(name='cl-init-userdata', kind='cloud-init-user-data', organization=org_id, content=file_contents1)
            with open(meta_data_filePath, "r+") as yaml_file2:
                file_contents2 = yaml_file2.read()
    #    print(file_contents2)
            sim_node_metadata = air_v1.user_configs.create(name='cl-init-metadata', kind='cloud-init-meta-data', organization=org_id, content=file_contents2)

        elif extension == "json":
            manifest_path = dot_file_path
            with open(manifest_path, "r") as manifest_file:
                manifest_data = json.load(manifest_file)
            simulation = air_v2.simulations.create_from(
                title=name_simulation,
                format=manifest_data.get("format"),
                ztp=ztp_contents,
                organization=org_id,
                content=manifest_data.get("content")
                )
            simulation.update(
                documentation=DOC_URL,
                )
            simulation_id = simulation.id
            bcm_headnode0 = air_v1.simulation_nodes.list(name='bcm-headnode0', simulation=simulation_id).pop()
            OOB_NODE = get_simulation_node(air_v1, simulation_id, "oob-mgmt-server")
#            bcm_headnode0 = air_v2.simulation_nodes.list(name='bcm-headnode0', simulation=simulation_id).pop()
#            bcm_headnode0 = air_v2.nodes.list(name='bcm-headnode0', simulation=simulation_id)
#            OOB_NODE = get_simulation_node(air_v2, simulation_id, "oob-mgmt-server")
            for config in air_v1.user_configs.list():
                if config.organization.id == org_id:
    #        print(config)
                    config.delete()
            with open(user_data_filePath, "r+") as yaml_file1:
                file_contents1 = yaml_file1.read()
    #    print(file_contents1)
            sim_node_shared_userdata = air_v1.user_configs.create(name='cl-init-userdata', kind='cloud-init-user-data', organization=org_id, content=file_contents1)
            with open(meta_data_filePath, "r+") as yaml_file2:
                file_contents2 = yaml_file2.read()
    #    print(file_contents2)
            sim_node_metadata = air_v1.user_configs.create(name='cl-init-metadata', kind='cloud-init-meta-data', organization=org_id, content=file_contents2)


        else:
            print("This is not a dot file")
            raise
    except:
        print("Unexpected response trying to create a new simulation from the topology object")
        raise
#    simulation_id = simulation.id
#    bcm_headnode0 = air_v1.simulation_nodes.list(name='bcm-headnode0', simulation=simulation_id).pop()
#    OOB_NODE = get_simulation_node(air, simulation_id, "oob-mgmt-server")
    #with open(cloud_init_filePath, "r+") as file:
    #    file_contents = file.read()
    ##    dict = yaml.load_all(file_contents)
    #    dict = yaml.safe_load(file_contents)
    # Detele org user/meta-data objects

    #with open(network_config_filePath, "r+") as yaml_file2:
    #    file_contents2 = yaml_file2.read()
    ##    print(file_contents2)
    #    sim_node_netconf = air_v1.user_configs.create(name='cl-init-netconf', kind='cloud-init-meta-data', organization=org_id, content=file_contents2)
    #print(sim_node_shared_userdata)
    #print(sim_node_metadata)
    bcm_headnode0.set_cloud_init_assignment({'user_data': sim_node_shared_userdata, 'meta_data': sim_node_metadata})
    #bcm_headnode0.set_cloud_init_assignment({'user_data': sim_node_shared_userdata, 'network_config': sim_node_netconf})
    simulation.start()
    print(f'Simulation ID : {simulation_id}')
    drop_file_with_file_executor(OOB_NODE, "oob-mgmt-server-script.sh", "/home/ubuntu/oob-mgmt-server-script.sh", ["bash /home/ubuntu/oob-mgmt-server-script.sh"])

    NET_TS = "https://192.168.200.250:32708/"
    AIR_NETQ = "https://api.air.netq.nvidia.com/"
    air_login = f"{AIR_URL}v1/login/"
    air_sim_list = f"{AIR_URL}v1/simulation/"
    air_sim_details = f"{AIR_URL}v2/simulations/{simulation_id}/"
    netq_login = f"{NET_TS}v1/login/"
    netq_air_login = f"{AIR_NETQ}netq/auth/v1/login"
    netq_air_inventory = f"{AIR_NETQ}netq/telemetry/v1/object/inventory"
    netq_key_query = f"{AIR_NETQ}netq/user/v1/access_key"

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

    sim_dict = sim_details.__dict__['_content'].decode('UTF-8')
    sim_dict = json.loads(sim_dict)
    netq_username = sim_dict["netq_username"]
    netq_password = sim_dict["netq_password"]

    print(netq_username)
    print(netq_password)


if __name__ == '__main__':
    main()




