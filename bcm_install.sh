#!/usr/bin/env  -S  bash -xuo pipefail
#netplan apply
#dhcpcd
#ip link set eth0 down
#ip addr flush dev eth0
#echo 'nameserver 192.168.200.1' | sudo tee /tmp/resolv.conf
#yes | cp /tmp/resolv.conf /etc/resolv.conf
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
#ansible-playbook -i inventory/hosts playbook.yml --skip-tags post_install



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

SERVICE="cmd"
if pgrep -x "$SERVICE" >/dev/null
then
    echo "$SERVICE is running, executing commands..."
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
    cat > /etc/bind/named.conf.global.options.include << 'EOF'
    dnssec-validation no;
    EOF

    cat > /etc/bind/named.conf.include << 'EOF'
    server 8.8.8.8 {
    edns no;
    };
    EOF

    systemctl restart named

    # Preconfigure BCM with the hosts
    /cm/local/apps/cmd/bin/cmsh -f /root/bcm_device.conf -x

    # Set BCM GUI and image root passwords
    (sleep 1; echo y; sleep 1; echo 3tango; sleep 1; echo 3tango; sleep 1;  echo y; sleep 1; echo 3tango; sleep 1; echo 3tango; sleep 1;  echo y; sleep 1; echo     3tango; sleep 1; echo 3tango; sleep 1; echo n) | /cm/local/apps/cmd/sbin/cm-change-passwd

    #/cm/local/apps/cmd/sbin/cm-manipulate-advanced-config.py -f /etc/bind/named.conf
    #/cm/local/apps/cmd/sbin/cm-manipulate-advanced-config.py -f /etc/dhcpd.conf
    #service cmd restart
    #/usr/bin/sed -i -e 's/option domain-name-servers    192.168.200.254/option domain-name-servers    192.168.200.1/g' /etc/dhcpd.conf
    #service dhcpd restart

else
    echo "$SERVICE is not running, exiting here."

fi
