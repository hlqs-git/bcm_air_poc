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

def find_hostname_from_role(arg_file, search_str, flags=0):

   #open the file
    fpath = os.path.join(arg_file)
    with open(fpath, "r") as file:
       #read the file contents
        file_contents = file.readlines()
        text_pattern = re.compile(re.escape(search_str), flags)
#        find_text = re.findall(re.escape(search_str), file_contents, flags=re.MULTILINE)
        file.seek(0)
#        file.truncate()
        for line in file_contents:
#            if re.findall(text_pattern, line):
            if search_str in line:
#                print(f"{search_str} : {line}", end='')
                line = re.sub('\n', '', line)
                line = line.split(" ")
                line = re.sub('\"', '', line[0])
#                print(line)
                HOST_MAC[line] = ""
                
    return HOST_MAC

def find_MAC_from_hostname(arg_file, hostname, flags=0):

   #open the file
    fpath = os.path.join(arg_file)
    with open(fpath, "r") as file:
       #read the file contents
        file_contents = file.readlines()
        search_str = "\"" + hostname + "\":\"eth0\""
        text_pattern = re.compile(re.escape(search_str), flags)
#        find_text = re.findall(re.escape(search_str), file_contents, flags=re.MULTILINE)
        file.seek(0)
#        file.truncate()
        for line in file_contents:
#            if re.findall(text_pattern, line):
            if search_str in line:
#                print(f"{search_str} : {line}", end='')
                line = re.sub('\n', '', line)
                line = line.split("=")
                line = re.sub(']', '', line[1])
                line = line.split("\"")
                line = line[1]
#                print(line)
                HOST_MAC[hostname] = line

HOST_MAC = {}
def main():
        
    parser = argparse.ArgumentParser()
    parser.add_argument("--ztp_script", type=str, help="target ZTP script to generate")
    parser.add_argument('--dot_file', type=str, help="dot file to create the topology")
    args = parser.parse_args()
    

    if args.dot_file:
        arg_dot_file = args.dot_file
    if args.ztp_script:
        arg_ztp_script = args.ztp_script


    print('''
#!/bin/bash
#
# ZTP Script
function error() {
 echo -e "e[0;33mERROR: The Zero Touch Provisioning script failed while running the command $BASH_COMMAND at line $BASH_LINENO.e[0m" >&2
}
exec >> /var/log/autoprovision 2>&1
trap error ERR
SSH_URL="http://192.168.200.1/authorized_keys"
# Uncomment to setup SSH key authentication for Ansible
mkdir -p /home/cumulus/.ssh
wget -qO /home/cumulus/.ssh/authorized_keys $SSH_URL

echo "changing password"
nv set system aaa user cumulus password 'Cumu1usLinux!'
nv set service ntp mgmt server 4.cumulusnetworks.pool.ntp.org iburst on
''')    
    

    search_str = "role=\"spine\""
    find_hostname_from_role(arg_dot_file, search_str)
    search_str = "role=\"leaf\""
    find_hostname_from_role(arg_dot_file, search_str)
    for hostname in HOST_MAC:
        find_MAC_from_hostname(arg_dot_file, hostname)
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

    print('''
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
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
   Welcome to \n
   Login with: cumulus/Cumu1usLinux!
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

EOT
cp /etc/issue /etc/issue.net
chmod 755 /etc/issue /etc/issue.net

# exclude /etc/hosts from nvue
nv set system config apply ignore /etc/hosts
nv config apply -y      

### Netq ###
# Netq CLI config:
#/usr/bin/netq config add cli server api.air.netq.nvidia.com access-key f65289a8dbffbf4174659cdbf13c1115558a21f9930ddddabda95bd02e563a56 secret-key gwqDbhcztgTzVPJhkGXx2lbhDAK75EPW5gHeaGe88Cw= prem CITC vrf mgmt port 443
#/usr/bin/netq config restart cli
# Netq-agent config:
#/usr/bin/netq config add agent server 192.168.200.250 port 31980 vrf mgmt
#/usr/bin/netq config restart agent
#/usr/bin/netq config restart cli

# CUMULUS-AUTOPROVISIONING
''')

    



if __name__ == '__main__':
    main()

