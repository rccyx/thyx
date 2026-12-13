FROM gentoo/portage:latest AS portage
FROM ghcr.io/astral-sh/uv:0.8.11 AS uv
FROM gentoo/stage3:latest
COPY --from=portage /var/db/repos/gentoo /var/db/repos/gentoo
COPY --from=uv /uv /usr/local/bin/uv
