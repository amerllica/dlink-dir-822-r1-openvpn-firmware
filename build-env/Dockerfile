FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c
ADD --checksum=sha256:a1a83af8cbd854af887b72ad196b1f4af58387815e21ced1000253a116a46e2a https://deb.debian.org/debian/pool/main/m/make-dfsg/make_4.3-4.1_amd64.deb /make.deb
RUN dpkg -i /make.deb && rm /make.deb
COPY tun.sh /usr/local/bin/
USER 1000:1000
WORKDIR /tmp
ENTRYPOINT ["bash", "/usr/local/bin/tun.sh"]
