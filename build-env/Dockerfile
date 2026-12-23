FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c
ADD --checksum=sha256:a1a83af8cbd854af887b72ad196b1f4af58387815e21ced1000253a116a46e2a https://deb.debian.org/debian/pool/main/m/make-dfsg/make_4.3-4.1_amd64.deb /make.deb
RUN dpkg -i /make.deb && rm /make.deb
ADD --checksum=sha256:4f08e092c76e425295a498cd547dc9b8f6a595473f3020ab8c96309b29872636 https://deb.debian.org/debian/pool/main/l/lzo2/liblzo2-2_2.10-2_amd64.deb /lzo.deb
ADD --checksum=sha256:3f96b16c9b985ea03cf70f90a05f4dc5c15039e845326f8f4293a3280fd0b2f4 https://deb.debian.org/debian/pool/main/s/squashfs-tools/squashfs-tools_4.5.1-1_amd64.deb /squashfs.deb
RUN dpkg -i /lzo.deb /squashfs.deb && rm /lzo.deb /squashfs.deb
COPY tun.sh audit.sh measure.sh /usr/local/bin/
USER 1000:1000
WORKDIR /tmp
ENTRYPOINT ["bash", "/usr/local/bin/tun.sh"]
