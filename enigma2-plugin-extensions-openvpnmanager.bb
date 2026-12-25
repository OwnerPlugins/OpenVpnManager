SUMMARY = "OpenVpnManager - OpenVPN and WireGuard made simple"
MAINTAINER = "Lululla"
SECTION = "extra"
PRIORITY = "optional"
LICENSE = "GPL-3.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=1ebbd3e34237af26da5dc08a4e440464"

inherit allarch gitpkgv

SRCREV = "${AUTOREV}"
PV = "2.2+git${SRCPV}"
PKGV = "2.2+git${GITPKGV}"
VER = "2.2"
PR = "r0"

SRC_URI = "git://github.com/Belfagor2005/OpenVpnManager.git;protocol=https;branch=main"

S = "${WORKDIR}/git"

FILES:${PN} = "/usr/*"

do_install() {
    cp -af --no-preserve=ownership ${S}/usr ${D}/
}
