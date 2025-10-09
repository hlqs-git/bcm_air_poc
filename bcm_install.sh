#!/usr/bin/env  -S  bash -xuo pipefail

systemctl stop unattended-upgrades
systemctl disable --now unattended-upgrades
sed -i 's/Unattended-Upgrade "1"/Unattended-Upgrade "0"/g' /etc/apt/apt.conf.d/20auto-upgrades

echo 'Acquire::ForceIPv4 "true";' | sudo tee /etc/apt/apt.conf.d/99force-ipv4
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
export ANSIBLE_LOG_PATH=/root/ansible_log.log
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

# pgrep -x cmd >/dev/null && echo "Process found" || echo
# grep failed=0 ansible_log.log
ANSIBLE_LOG="/root/ansible_log.log"
SERVICE="cmd"
if pgrep -x "$SERVICE" >/dev/null && grep -q "failed=0" $ANSIBLE_LOG;
then
    echo "$SERVICE is running and installation finished without errors. Executing commands..."
    # Insert Cumulus ZTP scripts into BCM ztp scipt : cumulus-ztp.sh
    FILE="/cm/local/apps/cmd/etc/htdocs/switch/template/cumulus-ztp.sh"
    if /usr/bin/grep -q "MAC_ADDR1=\$(cat \/sys\/class\/net\/eth0\/address)" "$FILE"; then
        echo "ZTP script has already been modified" #  was found, skipping
    else #  was NOT found, executing
        sed -i '/echo \"\[ztp:start\]\"/{
            s/echo \"\[ztp:start\]\"//g
            r /root/ztp_0_start.sh
        }' "$FILE"

        sed -i '/echo \"\[ztp:end\]\"/{
            s/echo \"\[ztp:end\]\"//g
            r /root/ztp_1_end.sh
        }' "$FILE"
    fi

    # DNSSEC and named corrections
    echo 'dnssec-validation no;' > /etc/bind/named.conf.global.options.include
    
    echo '
    server 8.8.8.8 {
    edns no;
    };' > /etc/bind/named.conf.include

    systemctl restart named

    # Preconfigure BCM with the hosts
    /cm/local/apps/cmd/bin/cmsh -f /root/bcm_device.conf

    # Set BCM GUI and image root passwords
    (sleep 1; echo y; sleep 1; echo 3tango; sleep 1; echo 3tango; sleep 1;  echo y; sleep 1; echo 3tango; sleep 1; echo 3tango; sleep 1;  echo y; sleep 1; echo     3tango; sleep 1; echo 3tango; sleep 1; echo n) | /cm/local/apps/cmd/sbin/cm-change-passwd
    echo "***"
    echo "***"
    echo "***"
    echo "BCM11 ansible installation is successful"
    echo "***"
    echo "***"
else
    echo "$SERVICE is not running and/or installation had some errors. Exiting here."
    echo "BCM11 ansible installation is unsuccessful. Please fix the problem and try again."

fi
 