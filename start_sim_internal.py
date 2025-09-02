import os
import sys
import json
import argparse
import time
#import yaml
from air_sdk import AirApi
from datetime import datetime, timedelta

USER_DATA = """
#cloud-config

# Enable SSH password auth
ssh_pwauth: true

# Unlock 'ubuntu' user and set password

  default_user:
    name: ubuntu
    gecos: Ubuntu
    groups: [adm, audio, cdrom, dialout, dip, floppy, lxd, netdev, plugdev, sudo, video]
    sudo: ["ALL=(ALL) NOPASSWD:ALL"]
    shell: /bin/bash
    lock_passwd: false
    ssh_authorized_keys: []
    hashed_passwd: "$6$xkTvfngAA73POwwQ$04SHizc9ksz01adGPCbXlL0kHBiYBjyqb5F/UMW0EiDTf9WKGwFms/Q0MpUxfOo5.qkfsdjqweXWxUPhbXRyP0" # 'nvidia'

  users:
    name: test
    hashed_passwd: "$6$kW4vfBM9kGgq4hr$TFtHW7.3jOECR9UCBuw9NrdSMJETzSVoNQGcVv2y.RqRUzWDEtYhYRkGvIpB6ml1fh/fZEVIgKbSXI9L1B6xF." # 'possible'
    shell: /bin/bash
    lock-passwd: false
    chpasswd: { expire: False }
    sudo: ALL=(ALL) NOPASSWD:ALL
    groups: users, admin


# Assign default netplan behavior to perform a DHCP request on 'eth0'
network:
  version: 2
  renderer: networkd
  ethernets:
    eth0:
      dhcp4: true
    eth1:
      addresses:
        - 10.10.10.1/24
      routes:
        - to: 172.0.0.0/8
          via: 10.10.10.2

"""


#USER = os.getenv('GITLAB_MASTER_USER')
#API_TOKEN_INT = os.getenv('GITLAB_MASTER_TOKEN')


user_data_filePath = 'user-data-test.txt'
meta_data_filePath = 'meta-data-test2.txt'
name_simulation = f"BCM AIR Simulation with cloud-init"
expires = "false"
sleep = "false"
#expires_at = get_time_delta(48)
ZTP_FILE = "cumulus-ztp.sh"
#network_config_filePath = 'network-config.txt'
dot_file_path = 'test-bcm.dot'




#air = AirApi(api_url=AIR_EXT_URL_PATH, username=USER, password=API_TOKEN_EXT,)
DIAGRAM_URL = f"https://raw.githubusercontent.com/berkink-nvidia-com/bcm-ansible-installer/refs/heads/main/bcm-air-poc.svg?token=GHSAT0AAAAAADCAII5PIM6ZB55GIJKZLFGWZ7YX2KQ"
DOC_URL = f"https://raw.githubusercontent.com/berkink-nvidia-com/bcm-ansible-installer/refs/heads/main/README_AIR_LAB.md?token=GHSAT0AAAAAADCAII5PRSMBVQOXL3WUZJI4Z7YXZKQ"


def main():

  parser = argparse.ArgumentParser()
  parser.add_argument('--username', type=str, help='Enter username')
  parser.add_argument('--api_key', type=str, help="Enter API key")
  parser.add_argument('--air_env', type=str, help="INTERNAL or EXTERNAL AIR environment")
  args = parser.parse_args()

  if args.username:
        USER = args.username
  if args.api_key:
        API_TOKEN = args.api_key
  if args.air_env:
        AIR_ENV = args.air_env

  if (AIR_ENV == "EXTERNAL") or (AIR_ENV == "INTERNAL"):
      if AIR_ENV == "EXTERNAL":
          org_id = '1846b260-0612-4f58-a64e-3bc519b11866'
          AIR_URL_PATH = 'https://air.nvidia.com/api/'
      if AIR_ENV == "INTERNAL":
          org_id = '7c8c6acf-dff6-4a8b-aa50-6d85e0abd471'
          AIR_URL_PATH = 'https://air-inside.nvidia.com/api/'

  air = AirApi(api_url=AIR_URL_PATH, username=USER, password=API_TOKEN,)
  air.client.default_read_timeout = 240


  with open(ZTP_FILE, "r+") as file:
    ztp_contents = file.read()

  #simulation = air.simulations.create(topology_data=dot_file_path, organization=org_id, ztp_script=ztp_contents, start=False)
  simulation = air.simulations.create(topology_data=dot_file_path, name=name_simulation, start=False, sleep=sleep, expires=expires, title=name_simulation, organization=org_id, ztp_script=ztp_contents,)
  simulation.topology.update(diagram_url=DIAGRAM_URL, documentation=DOC_URL)
  simulation.topology.refresh()

  bcm_headnode0 = air.simulation_nodes.list(name='bcm-headnode0', simulation=simulation).pop()

  #with open(cloud_init_filePath, "r+") as file:
  #    file_contents = file.read()
  ##    dict = yaml.load_all(file_contents)
  #    dict = yaml.safe_load(file_contents)

  # Detele org user/meta-data objects
  for config in air.user_configs.list():
      if config.organization.id == org_id:
  #        print(config)
          config.delete()

  with open(user_data_filePath, "r+") as yaml_file1:
      file_contents1 = yaml_file1.read()
  #    print(file_contents1)
      sim_node_shared_userdata = air.user_configs.create(name='cl-init-userdata', kind='cloud-init-user-data', organization=org_id, content=file_contents1)

  with open(meta_data_filePath, "r+") as yaml_file2:
      file_contents2 = yaml_file2.read()
  #    print(file_contents2)
      sim_node_metadata = air.user_configs.create(name='cl-init-metadata', kind='cloud-init-meta-data', organization=org_id, content=file_contents2)

  #with open(network_config_filePath, "r+") as yaml_file2:
  #    file_contents2 = yaml_file2.read()
  ##    print(file_contents2)
  #    sim_node_netconf = air.user_configs.create(name='cl-init-netconf', kind='cloud-init-meta-data', organization=org_id, content=file_contents2)

  #print(sim_node_shared_userdata)
  #print(sim_node_metadata)
  bcm_headnode0.set_cloud_init_assignment({'user_data': sim_node_shared_userdata, 'meta_data': sim_node_metadata})
  #bcm_headnode0.set_cloud_init_assignment({'user_data': sim_node_shared_userdata, 'network_config': sim_node_netconf})

  simulation.start()
  print(f'Simulation.id : {simulation.id}')

if __name__ == '__main__':
    main()






