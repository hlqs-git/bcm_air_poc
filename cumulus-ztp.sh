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
leaf_su00_r0=44\:38\:39\:22\:aa\:40
leafsu00r1=44\:38\:39\:22\:aa\:41
leafsu00r2=44\:38\:39\:22\:aa\:42
leafsu00r3=44\:38\:39\:22\:aa\:43
leafsu01r0=44\:38\:39\:22\:aa\:44
leafsu01r1=44\:38\:39\:22\:aa\:45
leafsu01r2=44\:38\:39\:22\:aa\:46
leafsu01r3=44\:38\:39\:22\:aa\:47
spine_s00=44\:38\:39\:22\:aa\:48
spine_s01=44\:38\:39\:22\:aa\:49
spine_s02=44\:38\:39\:22\:aa\:4A
spine_s03=44\:38\:39\:22\:aa\:4B
if [ $MAC_ADDR = $leaf_su00_r0 ]; then
    echo "leaf-su00-r0"
    nv set system hostname "leaf-su00-r0"
elif [ $MAC_ADDR = $leafsu00r1 ]; then
    echo "leaf-su00-r1"
    nv set system hostname "leaf-su00-r1"
elif [ $MAC_ADDR = $leafsu00r2 ]; then
    echo "leaf-su00-r2"
    nv set system hostname "leaf-su00-r2"
elif [ $MAC_ADDR = $leafsu00r3 ]; then
    echo "leaf-su00-r3"
    nv set system hostname "leaf-su00-r3"
elif [ $MAC_ADDR = $leafsu01r0 ]; then
    echo "leaf-su01-r0"
    nv set system hostname "leaf-su01-r0"
elif [ $MAC_ADDR = $leafsu01r1 ]; then
    echo "leaf-su01-r1"
    nv set system hostname "leaf-su01-r1"
elif [ $MAC_ADDR = $leafsu01r2 ]; then
    echo "leaf-su01-r2"
    nv set system hostname "leaf-su01-r2"
elif [ $MAC_ADDR = $leafsu01r3 ]; then
    echo "leaf-su01-r3"
    nv set system hostname "leaf-su01-r3"
elif [ $MAC_ADDR = $spine_s00 ]; then
    echo "spine-s00"
    nv set system hostname "spine-s00"
elif [ $MAC_ADDR = $spine_s01 ]; then
    echo "spine-s01"
    nv set system hostname "spine-s01"
elif [ $MAC_ADDR = $spine_s02 ]; then
    echo "spine-s02"
    nv set system hostname "spine-s02"
elif [ $MAC_ADDR = $spine_s03 ]; then
    echo "spine-s03"
    nv set system hostname "spine-s03"
fi
nv config diff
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
