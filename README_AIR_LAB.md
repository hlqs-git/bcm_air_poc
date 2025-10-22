<!-- AIR:tour -->

# BCM 11.25.08 Unified AIR lab on SPC-X 2-Tier topology with RCP plugin

The purpose of this AIR lab is to provide a BCM managed environment with SPC-X 2-Tier topology, built with 2 Scalable Units.
Therefore, there are 4 spine and 8 leaf switches as SPC-X reference architecture (1.3) and 6 compute nodes attached to them and demonstrate powerful features of BCM and RCP plugin. Additonally we have another VM that would make the run.ai K8S cluster.

The lab is based on the following topology:
![bcm-air-poc](BCM_RCP_SPC-X_1.3.png)  

## List of Nodes

| Node name       | interface | IP address        |  MAC address        |
| --------------- | --------- |------------------ |-------------------- |
| oob-mgmt-server | eth1      |  192.168.200.1    | random              |
| bcm-headnode0   | eth0      |  192.168.200.254  | 44:38:39:22:a2:54   |
| leaf-su00-r0    | eth0      |  192.168.200.40   | 44:38:39:22:aa:40   |
| leaf-su00-r1    | eth0      |  192.168.200.41   | 44:38:39:22:aa:41   |
| leaf-su00-r2    | eth0      |  192.168.200.42   | 44:38:39:22:aa:42   |
| leaf-su00-r3    | eth0      |  192.168.200.43   | 44:38:39:22:aa:43   |
| leaf-su01-r0    | eth0      |  192.168.200.44   | 44:38:39:22:aa:44   |
| leaf-su01-r1    | eth0      |  192.168.200.45   | 44:38:39:22:aa:45   |
| leaf-su01-r2    | eth0      |  192.168.200.46   | 44:38:39:22:aa:46   |
| leaf-su01-r3    | eth0      |  192.168.200.47   | 44:38:39:22:aa:47   |
| spine-s00       | eth0      |  192.168.200.48   | 44:38:39:22:aa:48   |
| spine-s01       | eth0      |  192.168.200.49   | 44:38:39:22:aa:49   |
| spine-s02       | eth0      |  192.168.200.50   | 44:38:39:22:aa:50   |
| spine-s03       | eth0      |  192.168.200.51   | 44:38:39:22:aa:51   |
| hgx-su00-h00    | eth0      |  192.168.200.14   | 44:38:39:22:aa:14   |
| hgx-su00-h01    | eth0      |  192.168.200.15   | 44:38:39:22:aa:15   |
| hgx-su00-h02    | eth0      |  192.168.200.16   | 44:38:39:22:aa:16   |
| hgx-su00-h03    | eth0      |  192.168.200.17   | 44:38:39:22:aa:17   |
| hgx-su00-h04    | eth0      |  192.168.200.18   | 44:38:39:22:aa:18   |
| hgx-su01-h00    | eth0      |  192.168.200.19   | 44:38:39:22:aa:19   |
| hgx-su01-h01    | eth0      |  192.168.200.20   | 44:38:39:22:aa:20   |
| hgx-su01-h02    | eth0      |  192.168.200.21   | 44:38:39:22:aa:21   |
| hgx-su01-h03    | eth0      |  192.168.200.22   | 44:38:39:22:aa:22   |
| hgx-su01-h04    | eth0      |  192.168.200.23   | 44:38:39:22:aa:23   |
| run-ai-master   | eth0      |  192.168.200.3    | 44:38:39:22:aa:03   |
| aarna           | eth0      |  192.168.200.4    | 44:38:39:22:aa:04   |
| netq-ts         | eth0      |  192.168.200.250  | 44:38:39:22:a2:50   |

## Access credentials for nodes

| Node name       | username  | Password          |
| --------------- | --------- |------------------ |
| oob-mgmt-server | ubuntu    | nvidia            |
| bcm-headnode0   | ubuntu    | nvidia            |
| leaf-su00-r0    | cumulus   | Cumu1usLinux!     |
| leaf-su00-r1    | cumulus   | Cumu1usLinux!     |
| leaf-su00-r2    | cumulus   | Cumu1usLinux!     |
| leaf-su00-r3    | cumulus   | Cumu1usLinux!     |
| leaf-su01-r0    | cumulus   | Cumu1usLinux!     |
| leaf-su01-r1    | cumulus   | Cumu1usLinux!     |
| leaf-su01-r2    | cumulus   | Cumu1usLinux!     |
| leaf-su01-r3    | cumulus   | Cumu1usLinux!     |
| spine-s00       | cumulus   | Cumu1usLinux!     |
| spine-s01       | cumulus   | Cumu1usLinux!     |
| spine-s02       | cumulus   | Cumu1usLinux!     |
| spine-s03       | cumulus   | Cumu1usLinux!     |
| hgx-su00-h00    | root      | 3tango            |
| hgx-su00-h01    | ubuntu    | nvidia            |
| hgx-su00-h02    | ubuntu    | nvidia            |
| hgx-su00-h03    | root      | 3tango            |
| hgx-su00-h04    | root      | 3tango            |
| hgx-su01-h00    | root      | 3tango            |
| hgx-su01-h01    | ubuntu    | nvidia            |
| hgx-su01-h02    | ubuntu    | nvidia            |
| hgx-su01-h03    | root      | 3tango            |
| hgx-su01-h04    | root      | 3tango            |
| run-ai-master   | ubuntu    | nvidia            |
| aarna           | ubuntu    | nvidia            |
| netq-ts         | nvidia    | nvidia            |

## Installation procedure

In order to start and pre-configure the lab first we need to clone this repository:
```
git clone https://gitlab.com/cumulus-consulting/goldenturtle/cumulus-linux-workshop/bcm_air_poc.git
```

Enter the folder containing the repository and switch to `cloud-init` branch:

```
cd bcm_air_poc
git checkout cloud-init
```

Before proceeding with the lab, please bear in mind that this lab (due to licensing availablility) can only run on INTERNAL AIR environment.  
Please make sure that you have an active API key for `air-inside.nvidia.com`.

ZTP configuration for Cumulus switches and BCM configuration for all nodes are generated by a script called `ZTP_gen.py`.
This script reads topology data from a dot file or a json file and based on static IP/MAC mappings, it generated proper ZTP script, so that each switch can set its own hostname correctly based on the corresponding MAC entry from the dot/json file. Additionally a BCM configuration file `bcm_device.conf` is generated with the entire BCM configuration again with the corresponding IP/MAC mappings from the dot/json file(s).  
Run the script as:  
`python3 ZTP_gen.py --dot_file bcm_rcp_spcx.dot`

This will output two ZTP files `ztp_0_start.sh` and `ztp_1_end.sh` which will be amended to BCM ZTP file later on during BCM installation.
Additionally a `bcm_device.conf` for BCM configuration. These files will be copied onto bcm-headnode0 VM using cloud-init and will be used by the installation script `bcm_install.sh` (explained further below).

If you would like to login to `bcm-headnode0` using SSH from public internet, you can create an SSH service mapped to `bcm-headnode:eth1` interface on AIR.
For security reasons, during simulation start cloud-init disables ssh PasswordAuthentication on `bcm-headnode0`. This is common practice and it's strongly suggested. Exposing `bcm-headnode0` with the default password creates a security hole and must be avoided. Therefore public-key ssh authentication is the only allowed ssh authentication method. In order to add your public-ssh key to `bcm-headnode0' before simulation creation, open `user-data.txt` file on a text editor and find the following section and add your ssh key to this file:

```
ssh_authorized_keys:
    - ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAk4wDOnY3FRPMsau9rXJZmL2cUDika7PquixS40QQHb eddsa-key-20250923
    - <your-ssh-key>...

```

In order to configure and start the AIR lab, we need to create a python virtual envrionment and install air_sdk module on it.  
Under the repository folder:
```
python3 -m venv venv
source venv/bin/activate
pip install air-sdk
```
Detailed information can be found : [AIR SDK documentation](https://docs.nvidia.com/networking-ethernet-software/nvidia-air/Air-Python-SDK/)

After that we are ready to execute python scripts that will interact with AIR environment and create the topology:
```
python3 start_sim.py --username <air_username> --api_key <air_api_key> --air_env [INTERNAL] --dot_file bcm_rcp_spcx.dot
```
This will configure and start the AIR lab. The script will output some important information that will come in handy later during the lab:

- Simulation ID
- Netq AIR username
- Netq AIR password

When the lab is provisioned on AIR and it's in LOADED state, please enable SSH service for oob-mgmt-server and HTTPS service (on port 8081) for bcm-headnode.
At this stage you will be able to login to oob-mgmt-server using SSH public key authentication. Your public key must be added in AIR and your local SSH client application (e.g. PuTTY) must have your private key. At first login oob-mgmt-server will ask you to change default `nvidia` password and will disconnect. Second time you start a session using public key authentication, you will be able to login.
However, due to some challenges we had with BCM ansible-installer playbook, we had to disable `eth0` local interface on `bcm-headnode0`. This interface and IP address on this interface will be configured during installation.
Therefore to start BCM11 installation, you must login to `bcm-headnode0` via console.  
Start a console connection to `bcm-headnode0` and login with the credentials given above.
After logging in, become `root` and check if `cloud-init` successfully created the following 5 files:  

```
root@bcm-headnode0:~# ls -al
total 176
drwx------  8 root root   4096 Oct  8 18:39 .
drwxr-xr-x 25 root root   4096 Oct  8 18:39 ..
drwxr-xr-x  5 root root   4096 Oct  8 18:20 .ansible
-rw-------  1 root root     82 Oct  8 18:39 .bash_history
-rw-r--r--  1 root root   3508 Oct  8 18:25 .bashrc
drwxr-xr-x  3 root root   4096 Oct  8 18:27 .cache
drwxr-xr-x  3 root root   4096 Oct  9 09:02 .cm
-rw-r--r--  1 root root    327 Nov 17  2024 .emacs
-rw-r--r--  1 root root    103 Nov 17  2024 .ldaprc
-rw-r--r--  1 root root   2276 Nov 17  2024 .nag.sh
-rw-r--r--  1 root root    161 Apr 22  2024 .profile
drwx------  2 root root   4096 Oct  8 18:34 .ssh
-rw-r--r--  1 root root   2727 Oct  8 18:16 bcm_device.conf            <==== 1. bcm device config file
-rwxr-xr-x  1 root root   2762 Oct  8 18:16 bcm_install.sh             <==== 2. bcm installer shell script
-rw-r--r--  1 root root   2733 Oct  8 18:16 ztp_0_start.sh             <==== 3. ztp script file1
-rw-r--r--  1 root root    137 Oct  8 18:16 ztp_1_end.sh               <==== 4. ztp script file2
-rwxr-xr-x  1 root root 90034322 Oct 8 18:16 bcm-spectrum-x_latest.deb <==== 5. RCP BCM Plugin installation package
```
Execute bcm installer from the same folder while logged in as `root` user:  
```
root@bcm-headnode0:~# ./bcm_install.sh
```
It will take roughly 30-40 minutes for the script to complete installation. At the end of the installation, you should see a text indicating installation is successful:
"BCM11 ansible installation is successful"

- Reboot bcm-headnode0 after successful installation.

If there was a problem during installation, you will see:
"BCM11 ansible installation is unsuccessful. Please fix the problem and try again."

In such case, please review the ansible log file : `/root/ansible_log.log`
Succesull installation should show something like this at the end of this file:
```
2025-10-08 18:38:30,666 p=29950 u=root n=ansible | localhost                  : ok=198  changed=99   unreachable=0    failed=0    skipped=51   rescued=0    ignored=0 
```
Please look for the failed ansible tasks and investigate how to fix them.


## BCM CLI and devices in BCM inventory:
At the end of `bcm_install.sh` script, there is a section to import a list of devices in this simulation into BCM.
`/cm/local/apps/cmd/bin/cmsh -f /root/bcm_device.conf` will configure BCM with all the devices in the AIR simulation.  

### NOTE : Bringing up all these nodes in BCM requires them to receive an IP address from BCM dhcp server and go through a `PXE boot` or `ZTP` process. This might take significant amount of time, especially for PXE nodes and, a reboot is necessary. To solve this issue, there is a script in the same repository that would send `RESET` command to AIR for a particular list of nodes:  

``` python3 air_node_reset.py --username <air_username> --api_key <air_api_key> --air_env [INTERNAL] --simulation_id <simulation_id> --node [all|node_name](except oob-mgmt-server|oob-mgmt-switch|bcm-headnode0) ``` 

This will reset a given node or all nodes that are in BCM inventory, so that they start bootstrapping and ZTP configuration. Run this from your local PC, where gitlab repository has been pulled.

Then you can login to BCM CLI shell. For this you need to use `cmsh` command:
```
root@bcm-headnode0:~# cmsh
[bcm-headnode0]% device list
Type             Hostname (key)   MAC                Category         IP               Network          Status
---------------- ---------------- ------------------ ---------------- ---------------- ---------------- ----------------
GenericDevice    hgx-su00-h01     44:38:39:22:AA:21                   192.168.200.15   internalnet      [   UP   ]
GenericDevice    hgx-su00-h02     44:38:39:22:AA:22                   192.168.200.16   internalnet      [   UP   ]
GenericDevice    hgx-su01-h01     44:38:39:22:AA:24                   192.168.200.18   internalnet      [   UP   ]
GenericDevice    hgx-su01-h02     44:38:39:22:AA:25                   192.168.200.19   internalnet      [   UP   ]
GenericDevice    netq-ts          44:38:39:22:AA:11                   192.168.200.250  internalnet      [   UP   ]
GenericDevice    run-ai-master    44:38:39:22:AA:26                   192.168.200.3    internalnet      [   UP   ]
HeadNode         bcm-headnode0    48:B0:2D:B4:5A:7E                   192.168.200.254  internalnet      [   UP   ]
PhysicalNode     hgx-su00-h00     44:38:39:22:AA:20  default          192.168.200.14   internalnet      [   UP   ]
PhysicalNode     hgx-su01-h00     44:38:39:22:AA:23  default          192.168.200.17   internalnet      [   UP   ]
Switch           leaf-su00-r0     44:38:39:22:AA:40                   192.168.200.20   internalnet      [   UP   ]
Switch           leaf-su00-r1     44:38:39:22:AA:41                   192.168.200.21   internalnet      [   UP   ]
Switch           leaf-su00-r2     44:38:39:22:AA:42                   192.168.200.22   internalnet      [   UP   ]
Switch           leaf-su00-r3     44:38:39:22:AA:43                   192.168.200.23   internalnet      [   UP   ]
Switch           leaf-su01-r0     44:38:39:22:AA:44                   192.168.200.24   internalnet      [   UP   ]
Switch           leaf-su01-r1     44:38:39:22:AA:45                   192.168.200.25   internalnet      [   UP   ]
Switch           leaf-su01-r2     44:38:39:22:AA:46                   192.168.200.26   internalnet      [   UP   ]
Switch           leaf-su01-r3     44:38:39:22:AA:47                   192.168.200.27   internalnet      [   UP   ]
Switch           spine-s00        44:38:39:22:AA:48                   192.168.200.28   internalnet      [   UP   ]
Switch           spine-s01        44:38:39:22:AA:49                   192.168.200.29   internalnet      [   UP   ]
Switch           spine-s02        44:38:39:22:AA:4A                   192.168.200.30   internalnet      [   UP   ]
Switch           spine-s03        44:38:39:22:AA:4B                   192.168.200.31   internalnet      [   UP   ]
[bcm-headnode0]%

```


### Connecting to BCM base-view web console
BCM web console serves from default TCP port 8081 via https. However in AIR environment, this port must be mapped to a "service" and enabled in the AIR simulation. And user will connect to worker_url and the tcp port number generated by AIR service:

![air_simulation](air_service_screenshot.png)  

```
https://<worker_url>:<tcp_port>/userportal  
https://<worker_url>:<tcp_port>/base-view  
```

Login using the following GUI credentials:
```
| Node name       | username  | Password          |
| --------------- | --------- |------------------ |
| bcm-headnode0   | root      | 3tango            |

```
<!-- AIR:page -->

### Installing RCP plugin for BCM

Take the latest version of RCP plugin for BCM, `bcm-spectrum-x_latest.deb`. Upload the file on BCM headnode using SCP. First copy the file to `oob-mgmt-server`, then copy it to `bcm-headnode0`.

Become root `sudo su -`

According to RCP plugin installation instructions, before the installation the following folders must be created manually:
- mkdir -p /var/spectrumx/files 
- mkdir -p /var/spectrumx/inventory
- mkdir -p /var/spectrumx/images
- mkdir -p /var/spectrumx/config
- vi /var/spectrumx/inventory/inventory.yaml
```
hosts:
  - hgx-su00-h00
  - hgx-su00-h01
  - hgx-su00-h02
  - hgx-su00-h03
  - hgx-su00-h04
  - hgx-su01-h00
  - hgx-su01-h01
  - hgx-su01-h02
  - hgx-su01-h03
  - hgx-su01-h04
 
leafs:
  - leaf-su00-r0
  - leaf-su00-r1
  - leaf-su00-r2
  - leaf-su00-r3
  - leaf-su01-r0
  - leaf-su01-r1
  - leaf-su01-r2
  - leaf-su01-r3
 
spines:
  - spine-s00
  - spine-s01
  - spine-s02
  - spine-s03

```

Download DOCA fw images for hardware installation
```
wget http://nbu-nfs.mellanox.com/auto/sw/release/doca/doca-host-repo/doca-repo-3.1.0_gb300/doca-repo-3.1.0-091516/artifacts-do_not_copy/ubuntu22.04-x86_64/doca-spcx-cc_3.1.0105-1_amd64.deb
wget http://nbu-nfs.mellanox.com/auto/sw/release/doca/doca-host-repo/doca-repo-3.1.0_gb300/doca-repo-3.1.0-091513/doca-host_3.1.0-091513-25.07-ubuntu2204_amd64.deb
```

Download cumulus image file for BCM from:
```
wget http://tetrabuild-1.mvlab.labs.mlnx/CumulusLinux-5.14.0_release/latest-vx-qa-amd64/images/cumulus-linux-vx-amd64.bin
```

Install and load RCP module:
```
dpkg -i bcm-spectrum-x_latest.deb
module load bcm-spectrum-x 
```

and finally run RCP:
```
bcm-spectrum-x --is_simulation
```

Follow the interactive menu with instructions and generate `config.yml` file and execute switch configuration:
```
root@bcm-headnode0:~# bcm-spectrum-x --is_simulation
 ✔  Use an existing config file.  No
 ✔  Choose the desired flow. switch
 ✔  Cumulus os. (image should be located at /cm/local/apps/cmd/etc/htdocs/switch/images)default is: cumulus-linux-5.5.0-mlx-amd64.bin cumulus-linux-5.10.0.bin
 ✔  System type ('h100', 'gb', 'b300') h100
 ✔  Topology type (2-tier | 2-tier-poc | 3-tier ) 2-tier
 ✔  Build Spectrum-x Topology from Recommended logic Or dot file (must be in /var/spectrumx/topology/topology.dot) recommended
 ✔  Number of Pods (1-32) 1
 ✔  Number of SUs 2
 ✔  Leaf rails can be 1 or 2, Default 2 2
 ✔  Enable switch telemetry histogram. (default internal) none
 ✔  Enter telemetry destinations as host:port, separated by commas
 ✔  Defines the snippet rsyslog configuration on switches
 ✔  Switches username for login. cumulus
 ✔  Switches password for login (not encrypted) Cumu1usLinux!
 ✔  IP protocol version ipv4
 ✔  First Octet of host IP, Default 172 (IPv4 only) 172
 ✔  Number of planes (1, 2, 4, 8) 1
 ✔  Leaf downlinks breakout (2, 4, 8) 2
 ✔  Switch breakout 2
 ✔  Are you sure you want to execute Spectrum-X ? save_only
 ✔  File name for the saved configuration. Default name: config.yaml config.yaml
root@bcm-headnode0:~# bcm-spectrum-x --is_simulation
 ✔  Use an existing config file.  Yes
 ✔  Choose the desired config file. config.yaml
 ✔  Choose the desired flow. switch
lib.host.configuration.host_configurator: MESSAGE  Host Configuration - skipping host clean.
lib.host.configuration.host_configurator: MESSAGE  Host Configuration - skipping host configuration and nic configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - download lite daemon on the cluster passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - Starting switches configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su01-r3 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
[WARNING]: Deprecation warnings can be disabled by setting `deprecation_warnings=False` in ansible.cfg.
[DEPRECATION WARNING]: Direct access to the `_available_variables` internal attribute is deprecated. This feature will be removed from ansible-core version 2.23. Use `available_variables` instead.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - spine-s01 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su01-r0 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su00-r2 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - spine-s02 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - spine-s03 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - spine-s00 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su00-r0 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su00-r1 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su00-r3 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su01-r1 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - leaf-su01-r2 - starting configuration.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - lite daemon installation passed successfully.
lib.switch.switch_configurator: MESSAGE  Switch Configuration - generating startup.yaml file.
lib.utils.node_utils: MESSAGE  Nodes Reboot - Going to reboot 12 nodes
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su01-r3 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - spine-s01 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su01-r0 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su00-r2 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - spine-s02 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - spine-s03 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - spine-s00 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su00-r0 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su00-r1 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su00-r3 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su01-r1 is up
lib.utils.node_utils: MESSAGE  Nodes Reboot - leaf-su01-r2 is up
lib.switch.switch_configurator: MESSAGE  Switch Configuration - Configured 12 of 12 switches.
```
<!-- AIR:page -->