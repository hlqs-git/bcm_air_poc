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

CUMULUS_CURRENT_RELEASE=$(cat /etc/lsb-release  | grep RELEASE | cut -d "=" -f2)
CUMULUS_CURRENT_RELEASE_minor=$(cat /etc/lsb-release  | grep RELEASE | cut -d "=" -f2 | cut -d "." -f2) 
# Use old command to change 'cumulus' account password and enable NTP service for older releases from CL 5.10
if [ "$CUMULUS_CURRENT_RELEASE_minor" -le 10 ]; then
    passwd -x 99999 cumulus
    echo 'cumulus:Cumu1usLinux!' | chpasswd
    # Uncomment to allow NTP to make large steps at service restart
    echo "tinker panic 0" >> /etc/ntp.conf
    systemctl enable ntp@mgmt
fi
# Use new nvue command to change 'cumulus' account password and enable NTP service for new releases from CL 5.11
if [ "$CUMULUS_CURRENT_RELEASE_minor" -ge 11 ]; then
    echo "changing password"
    nv set system aaa user cumulus password 'Cumu1usLinux!'
    nv set service ntp mgmt server 4.cumulusnetworks.pool.ntp.org iburst on
    nv config apply -y
fi

 # Uncomment to make user cumulus passwordless sudo
echo "cumulus ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/10_cumulus

# Uncomment to enable all debian sources & netq apps3 repo
sed -i 's/#deb/deb/g' /etc/apt/sources.list
wget -qO pubkey https://apps3.cumulusnetworks.com/setup/cumulus-apps-deb.pubkey
apt-key add pubkey
rm pubkey

# Pre-login banner
cat <<EOT > /etc/issue
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
   Welcome to \n
   Login with: cumulus/Cumu1usLinux!
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

EOT
cp /etc/issue /etc/issue.net
chmod 755 /etc/issue /etc/issue.net

 #reboot
exit 0
#CUMULUS-AUTOPROVISIONING
