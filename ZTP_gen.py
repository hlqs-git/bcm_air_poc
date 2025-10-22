#!/usr/bin/env python3
""" Python script to generate a ZTP script out of dot file """
""" HOW to Use """
""" python doc_update_test.py --dot_file abc.dot --ztp_script def.sh """

import re
import argparse
import sys
import os
#import git
#from git import Repo
import os,subprocess
from contextlib import redirect_stdout
import json
import ast
from typing import Any, Dict

def parse_topology_file(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        print(f"ERROR: topology file '{path}' does not exist.", file=sys.stderr)
        sys.exit(2)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: failed to parse JSON file '{path}': {e}", file=sys.stderr)
        sys.exit(2)
    except OSError as e:
        print(f"ERROR: cannot read topology file '{path}': {e}", file=sys.stderr)
        sys.exit(2)


def find_hostname_from_os(arg_file, search_os, extension, flags=0):
    if extension == "dot":
   #open the file
        fpath = os.path.join(arg_file)
        with open(fpath, "r") as file:
           #read the file contents
            file_contents = file.readlines()
            #text_pattern = re.compile(re.escape(search_os), flags)
            text_pattern = re.compile(search_os)
#            find_text = re.findall(re.escape(search_os), file_contents, flags=re.MULTILINE)
            file.seek(0)
#            file.truncate()
            for line in file_contents:
#                if re.findall(text_pattern, line):
                if search_os in line:
#                    print(f"{search_os} : {line}", end='')
                    line = re.sub('\n', '', line)
                    line = line.split(" ")
                    line = re.sub('\"', '', line[0])
#                    print(line)
                    HOST_MAC[line] = ""

    if extension == "json":
        with open(arg_file, "r") as manifest_file:
            manifest_data = json.load(manifest_file)
            a = manifest_data.get("content")
#            print(a["nodes"]["bcm-headnode0"]["os"])
            b = a.get("nodes")
#            print(b)
            for line in b:
#                print(b[line]["management_mac"])
                if search_os in b[line]["os"]:
#                    print(f"{line},{b[line]["os"]}")
                    HOST_MAC[line] = ""

    return HOST_MAC

def find_MAC_from_hostname(arg_file, extension, flags=0):
    if extension == "dot":
   #open the file
        fpath = os.path.join(arg_file)
        with open(fpath, "r") as file:
           #read the file contents
            file_contents = file.readlines()
#            find_text = re.findall(re.escape(search_str), file_contents, flags=re.MULTILINE)
            file.seek(0)
#            file.truncate()
            for hostname in HOST_MAC:
                search_str = "\"" + hostname + "\":\"eth0\""
                text_pattern = re.compile(re.escape(search_str), flags)
                for line in file_contents:
#                    if re.findall(text_pattern, line):
                    if search_str in line:
#                        print(f"{search_str} : {line}", end='')
                        line = re.sub('\n', '', line)
                        line = line.split("=")
                        line = re.sub(']', '', line[1])
                        line = line.split("\"")
                        line = line[1]
#                        print(line)
                        HOST_MAC[hostname] = line
#   "management_mac": "44:38:39:22:aa:40",
    if extension == "json":
        with open(arg_file, "r") as manifest_file:
            manifest_data = json.load(manifest_file)
            a = manifest_data.get("content")
#            print(a["nodes"]["bcm-headnode0"]["management_mac"])
            b = a.get("nodes")
            search_str = "management_mac"
            for hostname in HOST_MAC:
#                print(a["nodes"][hostname][search_str])
                HOST_MAC[hostname] = a["nodes"][hostname][search_str]
#            for hostname in HOST_MAC:
#                print(hostname)
#                print(b[line]["management_mac"])
#                HOST_MAC[hostname] = line
#                if search_str in b[line]["os"]:

def find_IP_from_hostname(arg_file, hostname, extension, flags=0):
    if extension == "dot":
   #open the file
        fpath = os.path.join(arg_file)
        with open(fpath, "r") as file:
           #read the file contents
            file_contents = file.readlines()
#            text_pattern = re.compile(re.escape(HOST_MAC), flags)
#            find_text = re.findall(re.escape(HOST_MAC), file_contents, flags=re.MULTILINE)
            file.seek(0)
#            file.truncate()
            # ["function':'server'", "cdrom':'bcm-11.25.08-ubuntu2404.iso'", "os':'generic/ubuntu2404'", "memory':'16384'", "c
            for line in file_contents:
#               if re.findall(text_pattern, line):
                host = f"{hostname}\" ["
                if (host) in line:
                    #print(line)
                    #host = f"\"{hostname}\" "
                    line = re.sub('\n', '', line)
                    line = re.sub("=", "':", line)
                    line = re.sub(" ", ",'", line)
                    #line = re.sub(host, '', line)
                    #line = re.sub(r"\"", "\'", line)
                    line = re.sub(r"\[", "", line)
                    line = re.sub(r"\]", "", line)
                    line = re.sub(r"\"", "'", line)
                    line = line.split(",")
                    line = line[-1]
                    line = re.sub(r"'mgmt_ip':","", line)
                    line = re.sub(r"'","", line)
                    #print(f"{hostname} {line}")
                    HOST_IP[hostname] = line

    if extension == "json":
        with open(arg_file, "r") as manifest_file:
            manifest_data = json.load(manifest_file)
            a = manifest_data.get("content")
#            print(a["nodes"]["bcm-headnode0"]["management_mac"])
            b = a.get("nodes")
            search_str = "management_ip"
            #for hostname in HOST_MAC:
#                print(a["nodes"][hostname][search_str])
            HOST_IP[hostname] = a["nodes"][hostname][search_str]

    return HOST_IP


HOST_MAC = {}
HOST_IP = {}

def main():
        
    parser = argparse.ArgumentParser()
    parser.add_argument("--ztp_script", type=str, help="target ZTP script to generate")
    parser.add_argument('--dot_file', type=str, help="dot file to create the topology")
    args = parser.parse_args()

    ztp_start_file = "ztp_0_start.sh"
    ztp_end_file = "ztp_1_end.sh"
    bcm_config_file = "bcm_device.conf"
    

    if args.dot_file:
        arg_dot_file = args.dot_file
    if args.ztp_script:
        arg_ztp_script = args.ztp_script

    with open(ztp_start_file, 'w') as f:
        with redirect_stdout(f):
            print(r'''
echo "[ztp:start]"

SSH_URL="http://192.168.200.1/authorized_keys"
# Uncomment to setup SSH key authentication for Ansible
mkdir -p /home/cumulus/.ssh
wget -qO /home/cumulus/.ssh/authorized_keys $SSH_URL

echo "changing password"
nv set system aaa user cumulus password 'Cumu1usLinux!'
nv set service ntp mgmt server 4.cumulusnetworks.pool.ntp.org iburst on
            ''')    
    

            extension = arg_dot_file.split(".")
            extension = extension[1]
            if extension == "dot":
                search_os = "os=\"cumulus-vx-"
                
            if extension == "json":
                search_os = "cumulus-vx-"
                
            # Where the magic happens
            find_hostname_from_os(arg_dot_file, search_os, extension)
            find_MAC_from_hostname(arg_dot_file, extension)

            print("MAC_ADDR=$(cat /sys/class/net/eth0/address)")
            #print(HOST_MAC)
            counter = 0
            list_of_hostnames = []
            shell_format_hostname = ""
            for hostname in HOST_MAC:
                out_to_script = hostname + "=" + HOST_MAC[hostname]
                out_to_script = re.sub('-', '_', out_to_script)
                shell_format_hostname = re.sub('-', '_', hostname)
                list_of_hostnames.append(shell_format_hostname)
        #        out_to_script = re.sub(':', '\\:', out_to_script)
                print(out_to_script)

            for item in list_of_hostnames:
                if counter == 0:
                    print(f"if [[ \"$MAC_ADDR\" = \"${item}\" ]]; then")
                    hostname = re.sub('_', '-', item)
                    print(f"    nv set system hostname {hostname}")
                    print(f"    echo \"{hostname}\"")
                if counter > 0:
                    print(f"elif [[ \"$MAC_ADDR\" = \"${item}\" ]]; then")
                    hostname = re.sub('_', '-', item)
                    print(f"    nv set system hostname {hostname}")
                    print(f"    echo \"{hostname}\"")
                counter += 1
            print("fi")

            print(r'''
nv config apply -y

# Uncomment to make user cumulus passwordless sudo
echo "cumulus ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/10_cumulus

# Uncomment to enable all debian sources & netq apps3 repo
#sed -i 's/#deb/deb/g' /etc/apt/sources.list
#wget -qO pubkey https://apps3.cumulusnetworks.com/setup/cumulus-apps-deb.pubkey
#apt-key add pubkey
#rm pubkey

# Pre-login banner
cat <<EOT > /etc/issue
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n
   Welcome to \n
   Login with: cumulus/Cumu1usLinux!\n
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!\n

EOT
cp /etc/issue /etc/issue.net
chmod 755 /etc/issue /etc/issue.net
          
            ''')
    
    with open(ztp_end_file, 'w') as f:
        with redirect_stdout(f):
            print(r'''

# exclude /etc/hosts from nvue
#nv set system config apply ignore /etc/hosts
#nv config apply -y      

echo "[ztp:end]"

            ''')

### BCM config file generation ###        
    with open(bcm_config_file, 'w') as f:
        with redirect_stdout(f):
            print(r'''partition
use base
set timeservers 0.cumulusnetworks.pool.ntp.org
commit
exit
device
use node001
remove
commit
exit            ''')

#device add switch leaf-su00-r0 192.168.200.20
#set mac 44:38:39:22:AA:40      

            list_of_hostnames = []
            shell_format_hostname = ""
### SWITCHES
            #print(HOST_MAC)
            for hostname in HOST_MAC:
                #print(hostname)
                find_IP_from_hostname(arg_dot_file, hostname, extension, flags=0)
            #print(HOST_IP)

            for hostname in HOST_MAC:
                print(f"device add switch {hostname} {HOST_IP[hostname]}")
                print(f"set mac {HOST_MAC[hostname]}")
                print(f"set disablesnmp yes")
                print(f"set hasclientdaemon yes")
                print(f"ztpsettings")
                print(f"set enableapi yes")
                print(f"commit")
                print(f"exit")

            ### RESET ### 
            HOST_MAC.clear()
            HOST_IP.clear()

### PXE HOSTS
            search_os_1 = "pxe"
            find_hostname_from_os(arg_dot_file, search_os_1, extension)
            find_MAC_from_hostname(arg_dot_file, extension)
            #print(HOST_MAC)
            for hostname in HOST_MAC:
                #print(hostname)
                find_IP_from_hostname(arg_dot_file, hostname, extension, flags=0)
            #print(HOST_IP)
            for hostname in HOST_MAC:
                print(f"device add PhysicalNode {hostname} {HOST_IP[hostname]}")
                print(f"set mac {HOST_MAC[hostname]}")
                print(f"commit")
                print(f"exit")

            ### RESET ### 
            HOST_MAC.clear()
            HOST_IP.clear()

### Ubuntu HOSTS
            search_os_1 = "generic/ubuntu2404"
            search_os_2 = "generic/ubuntu2204"
            find_hostname_from_os(arg_dot_file, search_os_1, extension)
            find_hostname_from_os(arg_dot_file, search_os_2, extension)
            find_MAC_from_hostname(arg_dot_file, extension)
            #print(HOST_MAC)
            for hostname in HOST_MAC:
                #print(hostname)
                find_IP_from_hostname(arg_dot_file, hostname, extension, flags=0)
            #print(HOST_IP)
            for hostname in HOST_MAC:
                if hostname != "bcm-headnode0":
                    print(f"device add GenericDevice {hostname} {HOST_IP[hostname]}")
                    print(f"set mac {HOST_MAC[hostname]}")
                    print(f"commit")
                    print(f"exit")

            ### RESET ### 
            HOST_MAC.clear()
            HOST_IP.clear()
### Netq TS
            search_os_1 = "netq-ts-cloud"
            find_hostname_from_os(arg_dot_file, search_os_1, extension)
            find_MAC_from_hostname(arg_dot_file, extension)
            #print(HOST_MAC)
            for hostname in HOST_MAC:
                #print(hostname)
                find_IP_from_hostname(arg_dot_file, hostname, extension, flags=0)
            #print(HOST_IP)
            for hostname in HOST_MAC:
                print(f"device add GenericDevice {hostname} {HOST_IP[hostname]}")
                print(f"set mac {HOST_MAC[hostname]}")
                print(f"commit")
                print(f"exit")

            

           

#            for hostname in HOST_MAC:
#                out_to_script = hostname
#                find_IP_from_hostname(arg_dot_file, hostname, extension, flags=0)
                # + " " + HOST_MAC[hostname]
#                out_to_script = re.sub('-', '_', out_to_script)
#                shell_format_hostname = re.sub('-', '_', hostname)
#                list_of_hostnames.append(out_to_script)
#                out_to_script = re.sub(':', '\\:', out_to_script)
#                print(f"device add switch {out_to_script} {HOST_IP[hostname]}")

if __name__ == '__main__':
    main()

