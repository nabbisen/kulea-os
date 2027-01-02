# VT-033 (H-006-02): the media specification of the TEST image. One keyword and
# one value on each line. It is not the media specification of a release.

release              8.0
architecture         amd64
version              0.1.0
image                kulea-os-0.1.0-amd64-test.img

# sizes of the partitions: the EFI system partition as in the installation
# image of the release, in sectors of 512 bytes; the two filesystems in MiB.
# The content filesystem: the smallest multiple of 512 MiB that leaves at
# least 15 % of it free
esp-sectors          960
environment-MiB      64
content-MiB          2560

# the names of the keys in /etc/signify of the assembly machine; all four are
# test keys, made in the build guest of this task
series-package-key      kuleatest-80-pkg
series-media-key        kuleatest-80-media
following-package-key   kuleatest-81-pkg
following-media-key     kuleatest-81-media

# the set directory: the files of the release directory for amd64 that
# KOS-ARC-05, section 2.1, names, and INSTALL.amd64 and BUILDINFO; not the
# installation image of the release
set-file             SHA256.sig
set-file             BUILDINFO
set-file             INSTALL.amd64
set-file             bsd
set-file             bsd.mp
set-file             bsd.rd
set-file             base80.tgz
set-file             comp80.tgz
set-file             game80.tgz
set-file             man80.tgz
set-file             xbase80.tgz
set-file             xfont80.tgz
set-file             xserv80.tgz
set-file             xshare80.tgz

# the packages by name without version: the names of the request of VT-010 for
# its working set, quirks, and the three test packages
package              quirks
package              xfce
package              xfce4-power-manager
package              xfce4-xkb
package              noto-cjk
package              orca
package              speech-dispatcher
package              espeak
package              toad
package              xfce4-screenshooter
package              ibus
package              ibus-gtk4
package              ibus-anthy
package              fcitx
package              fcitx-gtk
package              fcitx-anthy
package              firefox-esr
package              thunderbird
package              libreoffice
package              atril
package              mpv
package              xarchiver
package              galculator
package              firefox-esr-i18n-ja
package              thunderbird-i18n-ja
package              libreoffice-i18n-ja
package              kulea-test-daemon
package              kulea-test-same
package              kulea-test-config

# the firmware archives, by name without version
firmware             vmm-firmware
