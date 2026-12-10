FROM archlinux:latest

ARG XMRIG_VERSION=6.26.0
ARG XMRIG_ARCHIVE=xmrig-6.26.0-linux-static-x64.tar.gz
ARG XMRIG_SHA256=fc6f8ae5f64e4f17481f7e3be29a1c56949f216a998414188003eae1db20c9e5

RUN pacman -Syu --noconfirm --disable-download-timeout && \
    pacman -S --noconfirm --needed \
      bash \
      ca-certificates \
      curl \
      git \
      htop \
      iproute2 \
      iputils \
      make \
      gcc \
      nano \
      nodejs \
      npm \
      openssh \
      procps-ng \
      python \
      sudo \
      vim \
      wget && \
    pacman -Scc --noconfirm

WORKDIR /opt/panel

COPY package.json package-lock.json* ./
RUN npm install --omit=dev

COPY server.js ./
COPY public ./public

RUN mkdir -p /opt/panel/public/vendor/xterm /opt/panel/public/vendor/xterm-fit && \
    cp node_modules/@xterm/xterm/css/xterm.css /opt/panel/public/vendor/xterm/xterm.css && \
    cp node_modules/@xterm/xterm/lib/xterm.js /opt/panel/public/vendor/xterm/xterm.js && \
    cp node_modules/@xterm/addon-fit/lib/addon-fit.js /opt/panel/public/vendor/xterm-fit/addon-fit.js

# O pacote oficial deve ser colocado manualmente em:
# xmrig-package/xmrig-6.26.0-linux-static-x64.tar.gz
COPY xmrig-package/${XMRIG_ARCHIVE} /tmp/xmrig.tar.gz

RUN echo "${XMRIG_SHA256}  /tmp/xmrig.tar.gz" | sha256sum -c - && \
    mkdir -p /opt/xmrig && \
    tar -xzf /tmp/xmrig.tar.gz -C /tmp && \
    test -x "/tmp/xmrig-${XMRIG_VERSION}/xmrig" && \
    cp "/tmp/xmrig-${XMRIG_VERSION}/xmrig" /opt/xmrig/xmrig && \
    chmod 755 /opt/xmrig/xmrig && \
    rm -rf /tmp/xmrig.tar.gz "/tmp/xmrig-${XMRIG_VERSION}"

RUN mkdir -p /data && chmod 700 /data

ENV PORT=8080 \
    DATA_DIR=/data \
    TERM=xterm-256color \
    PANEL_USER=admin

EXPOSE 8080

CMD ["node", "/opt/panel/server.js"]
