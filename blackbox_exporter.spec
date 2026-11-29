%global debug_package %{nil}
%global user prometheus
%global group prometheus

Name: blackbox_exporter
Version: 0.29.1
Release: 1%{?dist}
Summary: Prometheus exporter for blackbox probing of endpoints
License: ASL 2.0
URL:     https://github.com/prometheus/blackbox_exporter

Source0: https://github.com/prometheus/blackbox_exporter/releases/download/v%{version}/%{name}-%{version}.linux-amd64.tar.gz
Source1: %{name}.unit
Source2: %{name}.default

%{?systemd_requires}
Requires(pre): shadow-utils

%description
The blackbox exporter allows blackbox probing of endpoints over HTTP, HTTPS,
DNS, TCP and ICMP.

%prep
%setup -q -n %{name}-%{version}.linux-amd64

%build
/bin/true

%install
mkdir -vp %{buildroot}%{_sharedstatedir}/prometheus
install -D -m 755 %{name} %{buildroot}%{_bindir}/%{name}
install -D -m 644 %{SOURCE2} %{buildroot}%{_sysconfdir}/default/%{name}
install -D -m 644 %{SOURCE1} %{buildroot}%{_unitdir}/%{name}.service
install -D -m 640 blackbox.yml %{buildroot}%{_sysconfdir}/prometheus/blackbox.yml


%pre
getent group prometheus >/dev/null || groupadd -r prometheus
getent passwd prometheus >/dev/null || \
useradd -r -g prometheus -d %{_sharedstatedir}/prometheus -s /sbin/nologin -c "Prometheus services" prometheus
exit 0

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun %{name}.service

%files
%defattr(-,root,root,-)
%caps(cap_net_raw=ep) %{_bindir}/%{name}
%config(noreplace) %{_sysconfdir}/default/%{name}
%dir %attr(755, %{user}, %{group}) %{_sharedstatedir}/prometheus
%{_unitdir}/%{name}.service
%config(noreplace) %attr(640, -, %{group})%{_sysconfdir}/prometheus/blackbox.yml

%changelog
* Sat Nov 28 2026 Ivan Garcia <igarcia@cloudox.org> - 0.29.1-1
- Update to 0.29.1
- Publish RPMs as GitHub release assets instead of copying them over SSH
- [SECURITY] Container images: Update CA certificates to distrust "emSign ECC Root CA - G3" and "Comodo AAA Services root" following the compromise of eMudhra intermediate CA private keys.
- [SECURITY] Build with Go 1.27.3 to fix vulnerabilities in `net/http`, `net/textproto`, `mime/multipart`, `crypto/tls`, `crypto/x509` and `html/template`. `crypto/x509` now rejects the compromised eMudhra intermediates on hosts with an outdated CA store.
- [SECURITY] Bump golang.org/x/net to v0.61.0 to fix HTTP/2 vulnerabilities (GO-2026-6603, GO-2026-6611, GO-2026-6612, GO-2026-6617). #1710
- [BUGFIX] Update cel-go to v0.32.0, now imported from `cel.dev/cel-go`. #1697
- [BUGFIX] Update client_golang to v1.25.0, common to v0.72.1 and brotli to v1.2.6. #1710 #1711
- 0.29.0 release notes:
- [CHANGE] Reduce log noise #1517
- [CHANGE] Fail if `prober` config contains invalid value #1521
- [FEATURE] Add websocket connection prober #1278
- [FEATURE] Add probe timeout metric #1571
- [FEATURE] Add tcp and unix prober metric for `tls_cipher_info` #1579
- [FEATURE] Add CRL certificate revocation checking #1583
- [ENHANCEMENT] prober: Handle single and double encoded target parameter #1525
- [ENHANCEMENT] prober: Randomize ICMP echo identifier to avoid SNAT session collision #1537
- [BUGFIX] Make HTTP scheme parsing case-insensitive #1137
- [BUGFIX] Return on grpc.NewClient error and propagate probe context #1557
- [BUGFIX] prober/unix: Return the TLS-config error instead of a nil error #1629
* Tue Mar 31 2026 Ivan Garcia <igarcia@cloudox.org> - 0.28.0-1
- Initial packaging for the 0.28.0 branch
