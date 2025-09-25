#!/usr/bin/env  -S  bash -xuo pipefail

systemctl stop unattended-upgrades
systemctl disable --now unattended-upgrades
sed -i 's/Unattended-Upgrade "1"/Unattended-Upgrade "0"/g' /etc/apt/apt.conf.d/20auto-upgrades

pip install PyMySQL python-ldap
mysql_secure_installation <<EOF

y
y
3tango
3tango
y
n
y
y
EOF

git clone https://github.com/berkink-nvidia-com/bcm-ansible-installer.git /home/ubuntu/bcm-ansible-installer
cd /home/ubuntu/bcm-ansible-installer
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-control-node.txt
ansible-galaxy collection install -r requirements.yml
ansible-playbook -i inventory/hosts playbook.yml

systemctl enable tftpd.socket
systemctl start tftpd.socket
export MODULES_USE_COMPAT_VERSION=1
export MODULEPATH=/cm/local/modulefiles:/cm/shared/modulefiles
source /cm/local/apps/environment-modules/current/init/bash
module load cmsh
module load cm-image
mkdir -p /mnt/dvd
mount /dev/cdrom /mnt/dvd/
cm-lite-daemon-repo /mnt/dvd

# Add Cumulus ZTP script into BCM ztp scipt
sed -i '/# CUMULUS-AUTOPROVISIONING/{
    s/# CUMULUS-AUTOPROVISIONING//g
    r /root/ztp_generated.sh
}' /cm/local/apps/cmd/etc/htdocs/switch/template/cumulus-ztp.sh

# Preconfigure BCM with the hosts
/cm/local/apps/cmd/bin/cmsh -f /root/bcm_device.conf -x > /root/config.log

# Set BCM GUI and image root passwords
(sleep 1; echo y; sleep 1; echo 3tango; sleep 1; echo 3tango; sleep 1;  echo y; sleep 1; echo 3tango; sleep 1; echo 3tango; sleep 1;  echo y; sleep 1; echo 3tango; sleep 1; echo 3tango; sleep 1; echo n) | /cm/local/apps/cmd/sbin/cm-change-passwd

/cm/local/apps/cmd/sbin/cm-manipulate-advanced-config.py -f /etc/bind/named.conf
/cm/local/apps/cmd/sbin/cm-manipulate-advanced-config.py -f /etc/dhcpd.conf
/usr/bin/sed -i -e 's/option domain-name-servers    192.168.200.254/option domain-name-servers    192.168.200.1/g' /etc/dhcpd.conf
/usr/bin/sed -i -e 's/option routers                192.168.200.254/option routers                192.168.200.1/g' /etc/dhcpd.conf
service dhcpd restart
