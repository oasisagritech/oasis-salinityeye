#!/bin/sh
# Install the SalinityEye logger as a service that starts at boot and restarts on failure.
# Run from the kit folder on the Raspberry Pi:  sudo sh service/install.sh
set -eu
[ "$(id -u)" -eq 0 ] || { echo "Run with sudo: sudo sh service/install.sh"; exit 1; }
user="${SUDO_USER:-pi}"
kit="$(cd "$(dirname "$0")/.." && pwd)"
here="$kit/service"
sed -e "s|@USER@|$user|g" -e "s|@KIT@|$kit|g" "$here/salinityeye-logger.service" > /etc/systemd/system/salinityeye-logger.service
if [ ! -f /etc/default/salinityeye ]; then
  sed -e "s|@USER@|$user|g" "$here/salinityeye.env" > /etc/default/salinityeye
fi
usermod -aG dialout "$user"
systemctl daemon-reload
systemctl enable --now salinityeye-logger.service
echo "Installed. Settings: /etc/default/salinityeye"
echo "Check it: systemctl status salinityeye-logger   Log: journalctl -u salinityeye-logger -f"
