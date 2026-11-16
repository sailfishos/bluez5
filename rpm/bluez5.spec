Name:       bluez5

Summary:    Bluetooth daemon
Version:    5.88
Release:    1
License:    GPLv2+
URL:        http://www.bluez.org/
Source0:    http://www.kernel.org/pub/linux/bluetooth/%{name}-%{version}.tar.gz
Source1:    obexd-wrapper
Source2:    obexd.conf
Source3:    bluez.tracing
Source4:    obexd.tracing
Source5:    mpris-proxy.service
Requires:   dbus >= 0.60
Requires:   bluez5-configs
Requires:   systemd
Requires:   oneshot
# /etc/obexd.conf requires find
Requires:   findutils
# For bluetooth group
Requires:   sailfish-setup
BuildRequires:  pkgconfig(cups)
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(libusb)
BuildRequires:  pkgconfig(udev)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(check)
BuildRequires:  pkgconfig(libical)
BuildRequires:  bison
BuildRequires:  flex
BuildRequires:  automake
BuildRequires:  autoconf
BuildRequires:  libtool
Conflicts: bluez
Obsoletes: %{name}-hcidump <= %{version}-%{release}
Provides:  %{name}-hcidump = %{version}-%{release}

%description
%{summary}.

%package configs-mer
Summary:    Bluetooth (bluez5) default configuration
Requires:   %{name} = %{version}-%{release}
Provides:   bluez5-configs
Conflicts:  bluez-configs-mer
%description configs-mer
%{summary}.

%package cups
Summary:    Bluetooth (bluez5) CUPS support
Requires:   %{name} = %{version}-%{release}
Requires:   cups
Conflicts:  bluez-cups
%description cups
%{summary}.

%package libs
Summary:    Bluetooth (bluez5) library
Requires(post): /sbin/ldconfig
Requires(postun): /sbin/ldconfig
Conflicts:  bluez-libs
%description libs
%{summary}.

%package libs-devel
Summary:    Bluetooth (bluez5) library development package
Requires:   bluez5-libs = %{version}
Conflicts:  bluez-libs-devel
%description libs-devel
%{summary}.

%package test
Summary:    Test utilities for Bluetooth (bluez5)
Requires:   %{name} = %{version}-%{release}
Requires:   dbus-python3
Requires:   python3-gobject
Conflicts:  bluez-test
%description test
%{summary}.

%package tools
Summary:    Command line tools for Bluetooth (bluez5)
# Readline is GPLv3+
BuildRequires: pkgconfig(readline)
Requires:   %{name} = %{version}-%{release}
Requires:   %{name}-tools-hciattach = %{version}-%{release}
Conflicts:  bluez-tools
%description tools
%{summary}.

%package tools-hciattach
Summary:    Command line tool for Bluetooth (bluez5)
Requires:   %{name} = %{version}-%{release}
Conflicts:  bluez-tools
%description tools-hciattach
%{summary}.

%package obexd
Summary:    OBEX server (bluez5)
BuildRequires: gcc-c++
BuildRequires: pkgconfig(Qt5Core)
BuildRequires: pkgconfig(Qt5DBus)
BuildRequires: pkgconfig(commhistory-qt5) >= 1.12.6
BuildRequires: pkgconfig(libpng)
BuildRequires: pkgconfig(libjpeg)
Requires:   %{name} = %{version}-%{release}
Requires:   obex-capability
Conflicts:  obexd
Conflicts:  obexd-server
%description obexd
%{summary}.

%package obexd-tools
Summary:    Command line tools for OBEX (bluez5)
%description obexd-tools
%{summary}.

%package tracing
Summary:    Configuration for bluez5 to enable tracing
Requires:   %{name} = %{version}-%{release}
Conflicts:  bluez-tracing
%description tracing
Will enable tracing for BlueZ 5

%package obexd-tracing
Summary:    Configuration for bluez5-obexd to enable tracing
%description obexd-tracing
Will enable tracing for BlueZ 5 OBEX daemon

%prep
%autosetup -n %{name}-%{version}

./bootstrap

%build
autoreconf --force --install

%configure \
    --with-contentfilter=helperapp \
    --with-phonebook=sailfish \
    --enable-map-sailfish \
    --with-systemdsystemunitdir=%{_unitdir} \
    --with-systemduserunitdir=%{_userunitdir} \
    --enable-deprecated \
    --enable-hid2hci \
    --enable-jolla-blacklist \
    --enable-jolla-dbus-access \
    --enable-jolla-did \
    --enable-library \
    --enable-nfc \
    --enable-option-checking \
    --enable-sailfish-exclude \
    --enable-sixaxis \
    --enable-test \
    --disable-autopair \
    --disable-hostname \
    --disable-manpages

%make_build

%install
%make_install

# bluez systemd integration
mkdir -p $RPM_BUILD_ROOT/%{_unitdir}/network.target.wants
ln -s ../bluetooth.service $RPM_BUILD_ROOT/%{_unitdir}/network.target.wants/bluetooth.service
(cd $RPM_BUILD_ROOT/%{_unitdir} && ln -s bluetooth.service dbus-org.bluez.service)

# bluez runtime files
install -d -m 0755 $RPM_BUILD_ROOT/%{_localstatedir}/lib/bluetooth

# bluez configuration
mkdir -p ${RPM_BUILD_ROOT}%{_sysconfdir}/bluetooth
for CONFFILE in profiles/input/input.conf profiles/network/network.conf src/main.conf ; do
install -v -m644 ${CONFFILE} ${RPM_BUILD_ROOT}%{_sysconfdir}/bluetooth/`basename ${CONFFILE}`
done

mkdir -p %{buildroot}%{_sysconfdir}/tracing/bluez/
cp -a %{SOURCE3} %{buildroot}%{_sysconfdir}/tracing/bluez/

# obexd wrapper
install -m755 -D %{SOURCE1} ${RPM_BUILD_ROOT}/%{_libexecdir}/obexd-wrapper
install -m644 -D %{SOURCE2} ${RPM_BUILD_ROOT}/%{_sysconfdir}/obexd.conf
sed -i 's,ExecStart=.*,ExecStart=/usr/libexec/obexd-wrapper,' \
${RPM_BUILD_ROOT}/%{_userunitdir}/obex.service

# obexd configuration
mkdir -p ${RPM_BUILD_ROOT}/%{_sysconfdir}/obexd/{plugins,noplugins}

# mpris-proxy service
install -m644 -D %{SOURCE5} ${RPM_BUILD_ROOT}/%{_userunitdir}/mpris-proxy.service
mkdir -p $RPM_BUILD_ROOT/%{_userunitdir}/post-user-session.target.wants
ln -s ../mpris-proxy.service $RPM_BUILD_ROOT/%{_userunitdir}/post-user-session.target.wants/mpris-proxy.service

# HACK!! copy manually missing tools
cp -a tools/bluetooth-player %{buildroot}%{_bindir}/
cp -a tools/btmgmt %{buildroot}%{_bindir}/
cp -a tools/obex-client-tool %{buildroot}%{_bindir}/
cp -a tools/obex-server-tool %{buildroot}%{_bindir}/
cp -a tools/obexctl %{buildroot}%{_bindir}/

# HACK!! copy manually missing test scripts
cp -a test/exchange-business-cards %{buildroot}%{_libdir}/bluez/test/
cp -a test/get-managed-objects %{buildroot}%{_libdir}/bluez/test/
cp -a test/get-obex-capabilities %{buildroot}%{_libdir}/bluez/test/
cp -a test/list-folders %{buildroot}%{_libdir}/bluez/test/
cp -a test/simple-obex-agent %{buildroot}%{_libdir}/bluez/test/

mkdir -p %{buildroot}%{_sysconfdir}/tracing/obexd/
cp -a %{SOURCE4} %{buildroot}%{_sysconfdir}/tracing/obexd/

# We don't need zsh stuff
rm -rf %{buildroot}%{_datadir}/zsh

# there is no macro for /lib/udev afaict
%define udevlibdir /lib/udev

%post libs -p /sbin/ldconfig

%postun libs -p /sbin/ldconfig

%preun
if [ "$1" -eq 0 ]; then
systemctl-user stop mpris-proxy.service ||:
fi

%post
systemctl-user daemon-reload ||:
systemctl-user reload-or-try-restart mpris-proxy.service ||:

%postun
systemctl-user daemon-reload ||:

%files
%{_libexecdir}/bluetooth/bluetoothd
%{_datadir}/dbus-1/system-services/org.bluez.service
/%{_unitdir}/bluetooth.service
/%{_unitdir}/network.target.wants/bluetooth.service
/%{_unitdir}/dbus-org.bluez.service
%{_bindir}/mpris-proxy
/%{_userunitdir}/mpris-proxy.service
/%{_userunitdir}/post-user-session.target.wants/mpris-proxy.service
%config %{_datadir}/dbus-1/system.d/bluetooth.conf
%dir %{_localstatedir}/lib/bluetooth

%files configs-mer
%config %{_sysconfdir}/bluetooth/*

%files cups
%{_exec_prefix}/lib/cups/backend/bluetooth

%files libs
%license COPYING
%{_libdir}/libbluetooth.so.*

%files libs-devel
%{_libdir}/libbluetooth.so
%dir %{_includedir}/bluetooth
%{_includedir}/bluetooth/*
%{_libdir}/pkgconfig/bluez.pc

%files test
%{_libdir}/bluez/test/*

%files tools
%{_bindir}/bluetooth-player
%{_bindir}/bluemoon
%{_bindir}/bluetoothctl
%{_bindir}/btattach
%{_bindir}/btmgmt
%{_bindir}/btmon
%{_bindir}/ciptool
%{_bindir}/hciconfig
%{_bindir}/hcitool
%{_bindir}/hex2hcd
%{_bindir}/isotest
%{_bindir}/l2ping
%{_bindir}/l2test
%{_bindir}/rctest
%{_bindir}/rfcomm
%{_bindir}/sdptool
/%{udevlibdir}/hid2hci
/%{_udevrulesdir}/97-hid2hci.rules

%files tools-hciattach
%{_bindir}/hciattach

%files obexd
%config %{_sysconfdir}/obexd.conf
%dir %{_sysconfdir}/obexd/
%dir %{_sysconfdir}/obexd/plugins/
%dir %{_sysconfdir}/obexd/noplugins/
%attr(2755,root,privileged) %{_libexecdir}/bluetooth/obexd
%{_libexecdir}/obexd-wrapper
%{_datadir}/dbus-1/services/org.bluez.obex.service
%{_datadir}/dbus-1/system.d/obex.conf
%{_userunitdir}/obex.service
%{_userunitdir}/dbus-org.bluez.obex.service

%files obexd-tools
%{_bindir}/obex-client-tool
%{_bindir}/obex-server-tool
%{_bindir}/obexctl

%files tracing
%dir %{_sysconfdir}/tracing/bluez
%config %{_sysconfdir}/tracing/bluez/bluez.tracing

%files obexd-tracing
%dir %{_sysconfdir}/tracing/obexd
%config %{_sysconfdir}/tracing/obexd/obexd.tracing
