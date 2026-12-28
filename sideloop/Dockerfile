FROM ghcr.io/nyamisty/altserver_builder_alpine_aarch64 AS builder
RUN git clone https://github.com/filippofinke/sideloop.git /sideloop \
    && git -C /sideloop checkout 3fcbd6c296c12c5976592f7f8321c6e10426a99d
COPY client-name.patch anisette.patch certificates.patch tls.patch /tmp/
RUN git clone --recursive --depth 1 --shallow-submodules -b ng-2026-11-05 \
        https://github.com/jaakkopalvaila/AltServer-Linux /src \
    && cd /src && test "$(git rev-parse HEAD)" = 8ab21362e47e7d24e18f54ad8a39a4400cf97ebe \
    && git apply /sideloop/altserver/*.patch \
    && sed -i '/AltServerApp::InstallApplication(/,/AltServerApp::PrepareDevice(/s/[[:space:]]*$//' \
        upstream_repo/AltServer/AltServerApp.cpp \
    && git apply --ignore-space-change /tmp/client-name.patch /tmp/anisette.patch \
    && git apply --ignore-space-change /tmp/certificates.patch /tmp/tls.patch \
    && mkdir build && cd build && make -f ../Makefile -j2 \
    && test "$(grep -c 'ResetProvisioning(' AltServer_patched/AltServerApp.cpp)" = 0 \
    && test "$(grep -c 'RevokeCertificate(' AltServer_patched/AltServerApp.cpp)" = 0 \
    && test "$(grep -Fc 'AnisetteData::fallbackSerial' ../src/AnisetteV3.cpp)" = 2 \
    && test "$(grep -c 'set_validate_certificates(true)' AltSign_patched/AppleAPI.cpp)" = 2 \
    && test "$(grep -Fc 'U("X-Apple-I-SRL-NO"), SerialHeader(anisetteData->deviceSerialNumber())' \
        AltSign_patched/AppleAPI+Authentication.cpp)" = 2 \
    && cp AltServer-* /AltServer

COPY ingress.patch signin.patch health.patch /tmp/
RUN cd /sideloop && git apply /tmp/ingress.patch /tmp/signin.patch /tmp/health.patch

FROM debian:trixie-slim
ARG BUILD_VERSION
LABEL io.hass.version="${BUILD_VERSION}" \
      io.hass.type="addon" \
      io.hass.arch="aarch64" \
      org.opencontainers.image.source="https://github.com/Minims/ha-addon-sideloop"

RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates coreutils curl libimobiledevice-utils nginx openssl python3 tzdata usbmuxd \
    && rm -rf /var/lib/apt/lists/* \
    && rm /etc/nginx/sites-enabled/default \
    && mkdir -p /var/lib/lockdown && rmdir /var/lib/lockdown \
    && ln -s /data/lockdown /var/lib/lockdown

# The static LibreSSL client reads /etc/ssl/cert.pem. Apple's GSA chain needs Apple Root CA.
RUN curl -fsSL --proto '=https' https://www.apple.com/appleca/AppleIncRootCertificate.cer -o /tmp/apple.cer \
    && echo "b0b1730ecbc7ff4505142c49f1295e6eda6bcaed7e2c68c5be91b5a11001f024  /tmp/apple.cer" | sha256sum -c - \
    && cp /etc/ssl/certs/ca-certificates.crt /etc/ssl/cert.pem \
    && openssl x509 -inform DER -in /tmp/apple.cer >> /etc/ssl/cert.pem \
    && rm /tmp/apple.cer

RUN curl -fsSL https://github.com/jkcoxson/netmuxd/releases/download/v0.4.3/netmuxd-aarch64-unknown-linux-gnu.tar.gz -o /tmp/netmuxd.tar.gz \
    && echo "a89d587b094184b41431bc343da6dfa890391ccc7d4b3d6bce02b524f3191ae6  /tmp/netmuxd.tar.gz" | sha256sum -c - \
    && tar xzf /tmp/netmuxd.tar.gz -C /usr/local/bin \
    && chmod 0755 /usr/local/bin/netmuxd && rm /tmp/netmuxd.tar.gz

COPY --from=builder /AltServer /usr/local/bin/AltServer
COPY --from=builder /src/LICENSE /usr/share/doc/altserver/copyright
COPY --from=builder /sideloop/scripts/ /usr/local/bin/
COPY --from=builder /sideloop/sideloop/ /opt/sideloop/
COPY --from=builder /sideloop/LICENSE /opt/sideloop/LICENSE
COPY ingress.conf /etc/nginx/conf.d/sideloop.conf
COPY run.sh /usr/local/bin/
RUN chmod 0755 /usr/local/bin/run.sh && nginx -t \
    && grep -aFq 'Enter two factor code' /usr/local/bin/AltServer \
    && grep -aFq 'X-Apple-Client-App-Name' /usr/local/bin/AltServer \
    && grep -aFq 'Sideloop' /usr/local/bin/AltServer \
    && grep -aFq 'C02000000000' /usr/local/bin/AltServer
# Keep the previous Anisette state available for rollback across the header change.
ENV XDG_CONFIG_HOME=/data/.config/sideloop-v2 PYTHONPATH=/opt PYTHONUNBUFFERED=1 ALTSERVER_ANISETTE_PROTOCOL=v3
WORKDIR /data
CMD ["/usr/local/bin/run.sh"]
