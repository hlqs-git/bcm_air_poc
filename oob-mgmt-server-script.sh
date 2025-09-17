#!/bin/bash
#
# This runs as root. Users use the system as cumulus
# mind your chmods and chowns for things you want user cumulus to use
#
sudo systemctl disable isc-dhcp-server
sudo service isc-dhcp-server stop
sudo service isc-dhcp-server status
