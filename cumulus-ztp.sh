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

MAC_ADDR=$(cat /sys/class/net/eth0/address)
leafsu00r0=44\:38\:39\:22\:aa\:45
if [ $MAC_ADDR = $leafsu00r0 ]; then
echo "true"
else
echo "false"
fi




nv config apply -y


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
