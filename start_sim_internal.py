import os
import sys
import json
#import yaml
from air_sdk import AirApi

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

user = 'berkink@nvidia.com'
api_token = 'OTBjOTk1ODktZWMzNi00NDM0LTllOTUtNWUzMjgzZjkxY2M0'
AIR_URL_PATH = 'https://air-inside.nvidia.com/api/'
user_data_filePath = 'user-data-test.txt'
meta_data_filePath = 'meta-data-test.txt'
dot_file_path = 'test-bcm.dot'
org_id = '7c8c6acf-dff6-4a8b-aa50-6d85e0abd471'

air = AirApi(api_url=AIR_URL_PATH, username=user, password=api_token,)
air.client.default_read_timeout = 240

simulation = air.simulations.create(topology_data=dot_file_path, organization=org_id, start=False)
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

# After running first time, it's stored under org_id and can be used again. Run following once and after it's stored, it can be commented out

#with open(cloud_init_filePath, "r") as file_handler:
with open(user_data_filePath, "r+") as yaml_file1:
    file_contents1 = yaml_file1.read()
    sim_node_shared_userdata = air.user_configs.create(name='cl-init-userdata', kind='cloud-init-user-data', organization=org_id, content=file_contents1)

with open(meta_data_filePath, "r+") as yaml_file2:
    file_contents2 = yaml_file2.read()
    sim_node_metadata = air.user_configs.create(name='cl-init-metadata', kind='cloud-init-meta-data', organization=org_id, content=file_contents2)

bcm_headnode0.set_cloud_init_assignment({'user_data': sim_node_shared_userdata, 'meta_data': sim_node_metadata})

simulation.start()







