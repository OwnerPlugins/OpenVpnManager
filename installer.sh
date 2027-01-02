#!/bin/bash
## setup command=wget -q --no-check-certificate https://raw.githubusercontent.com/Belfagor2005/OpenVpnManager/main/installer.sh -O - | /bin/sh

version='2.9'
changelog='NordVPN with an access token, port of the phone page, IPv6 never outside the VPN'
TMPPATH=/tmp/openvpnmanager-install
FILEPATH=/tmp/openvpnmanager-main.tar.gz

echo "Starting OpenVpnManager installation..."

# Determine plugin path based on architecture
if [ ! -d /usr/lib64 ]; then
    PLUGINPATH=/usr/lib/enigma2/python/Plugins/Extensions/OpenVpnManager
else
    PLUGINPATH=/usr/lib64/enigma2/python/Plugins/Extensions/OpenVpnManager
fi

# Cleanup function
cleanup() {
    echo "Cleaning up temporary files..."
    [ -d "$TMPPATH" ] && rm -rf "$TMPPATH"
    [ -f "$FILEPATH" ] && rm -f "$FILEPATH"
}

# Detect OS type
detect_os() {
    if [ -f /var/lib/dpkg/status ]; then
        OSTYPE="DreamOs"
        STATUS="/var/lib/dpkg/status"
    elif [ -f /etc/opkg/opkg.conf ] || [ -f /var/lib/opkg/status ]; then
        OSTYPE="OE"
        STATUS="/var/lib/opkg/status"
    else
        OSTYPE="Unknown"
        STATUS=""
    fi
    echo "Detected OS type: $OSTYPE"
}

detect_os

# OpenVpnManager needs Python 3
if ! (python --version || python3 --version) 2>&1 | grep -q '^Python 3\.'; then
    if ! python3 --version >/dev/null 2>&1; then
        echo "OpenVpnManager requires a Python 3 image (OpenPLi 9+, OpenATV 7+)."
        exit 1
    fi
fi
echo "Python3 image detected"

# Cleanup before starting
cleanup
mkdir -p "$TMPPATH"

# Install wget if missing
if ! command -v wget >/dev/null 2>&1; then
    echo "Installing wget..."
    case "$OSTYPE" in
        "DreamOs")
            apt-get update && apt-get install -y wget || { echo "Failed to install wget"; exit 1; }
            ;;
        "OE")
            opkg update && opkg install wget || { echo "Failed to install wget"; exit 1; }
            ;;
        *)
            echo "Unsupported OS type. Cannot install wget."
            exit 1
            ;;
    esac
else
    echo "wget is available"
fi

# Download and extract
echo "Downloading OpenVpnManager..."
wget --no-check-certificate 'https://github.com/Belfagor2005/OpenVpnManager/archive/refs/heads/main.tar.gz' -O "$FILEPATH"
if [ $? -ne 0 ]; then
    echo "Failed to download OpenVpnManager package!"
    cleanup
    exit 1
fi

echo "Extracting package..."
tar -xzf "$FILEPATH" -C "$TMPPATH"
if [ $? -ne 0 ]; then
    echo "Failed to extract OpenVpnManager package!"
    cleanup
    exit 1
fi

# The old version is removed only when the new one is complete
if [ ! -f "$TMPPATH/OpenVpnManager-main/usr/lib/enigma2/python/Plugins/Extensions/OpenVpnManager/plugin.py" ]; then
    echo "The downloaded package is not complete: nothing has been changed. Try again later."
    cleanup
    exit 1
fi

# Remove an older version (settings and profiles stay in /etc/enigma2/openvpnmanager)
if [ -d "$PLUGINPATH" ]; then
    echo "Removing the previous version of OpenVpnManager..."
    rm -rf "$PLUGINPATH"
fi

# Install plugin files
echo "Installing plugin files..."
mkdir -p "$PLUGINPATH"

if [ -d "$TMPPATH/OpenVpnManager-main/usr/lib/enigma2/python/Plugins/Extensions/OpenVpnManager" ]; then
    cp -r "$TMPPATH/OpenVpnManager-main/usr/lib/enigma2/python/Plugins/Extensions/OpenVpnManager"/* "$PLUGINPATH/" 2>/dev/null
    echo "Copied from standard plugin directory"
elif [ -d "$TMPPATH/OpenVpnManager-main/usr" ]; then
    cp -r "$TMPPATH/OpenVpnManager-main/usr"/* /usr/ 2>/dev/null
    echo "Copied entire usr structure"
else
    echo "Could not find plugin files in extracted archive"
    find "$TMPPATH" -type d | head -n 10
    cleanup
    exit 1
fi

# Script templates must stay executable
chmod 755 "$PLUGINPATH/dns.sh"

# Old work folder from previous versions

sync

# Verify installation
echo "Verifying installation..."
if [ -f "$PLUGINPATH/plugin.py" ]; then
    echo "Plugin installed in: $PLUGINPATH"
else
    echo "Plugin installation failed!"
    cleanup
    exit 1
fi

# Cleanup
cleanup
sync

# System info
FILE="/etc/image-version"
box_type=$(head -n 1 /etc/hostname 2>/dev/null || echo "Unknown")
distro_value=$(grep '^distro=' "$FILE" 2>/dev/null | awk -F '=' '{print $2}')
distro_version=$(grep '^version=' "$FILE" 2>/dev/null | awk -F '=' '{print $2}')
if [ -z "$distro_value" ]; then # OpenPLi: "openpli 10.0-release \n \l"
    distro_value=$(awk 'NF {print $1; exit}' /etc/issue 2>/dev/null)
    distro_version=$(awk 'NF {print $2; exit}' /etc/issue 2>/dev/null)
fi
python_vers=$(python3 --version 2>/dev/null || python --version 2>&1)

cat <<EOT

#########################################################
#               INSTALLED SUCCESSFULLY                  #
#                developed by LULULLA                   #
#               https://corvoboys.org                   #
#########################################################
#           your Device will RESTART Now                #
#########################################################
Debug information:
BOX MODEL: $box_type
OS SYSTEM: $OSTYPE
PYTHON: $python_vers
IMAGE NAME: ${distro_value:-Unknown}
IMAGE VERSION: ${distro_version:-Unknown}
PLUGIN VERSION: $version
CHANGES: $changelog
EOT

sleep 3
# Enigma2 saves its settings before it closes. In a new session: this script may have been started by Enigma2 itself
if command -v init >/dev/null 2>&1; then
    if command -v setsid >/dev/null 2>&1; then
        setsid sh -c 'init 4; sleep 8; init 3' > /dev/null 2>&1 < /dev/null &
    else
        nohup sh -c 'init 4; sleep 8; init 3' > /dev/null 2>&1 < /dev/null &
    fi
else
    killall enigma2 > /dev/null 2>&1
fi
exit 0
