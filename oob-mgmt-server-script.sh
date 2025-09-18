#!/bin/bash
#
# This runs as root. Users use the system as cumulus
# mind your chmods and chowns for things you want user cumulus to use
#
systemctl disable isc-dhcp-server
service isc-dhcp-server stop
