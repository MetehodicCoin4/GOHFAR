FROM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

RUN apt-get update \
 && apt-get install -y --no-install-recommends gcc gfortran \
 && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
      numpy==2.2.6 \
      apexpy==2.1.1 \
      aacgmv2==2.7.1

RUN pip install --no-cache-dir \
      matplotlib==3.11.2 \
      shapely==2.2.0 \
      pyproj==3.8.0 \
      certifi==2026.11.20 \
      contourpy==1.4.0 \
      cycler==0.12.1 \
      fonttools==4.69.1 \
      kiwisolver==1.5.1 \
      packaging==26.4 \
      pillow==13.0.0 \
      pyparsing==3.3.3 \
      python-dateutil==4.0.0 \
      tzdata==2026.6

ADD --chmod=644 --checksum=sha256:e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b \
    https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_50m_land.geojson \
    /usr/local/share/ne_50m_land.geojson

ADD --chmod=644 --checksum=sha256:b98cb96cc8a6206dae08c063d60902df7e6d40f86139ebdb97256704253c9c69 \
    https://raw.githubusercontent.com/google/fonts/97b86ff6f36da243cc5de16185f9e82eebec2970/ofl/b612mono/B612Mono-Regular.ttf \
    /usr/local/share/B612Mono-Regular.ttf

ENV MPLCONFIGDIR=/tmp/matplotlib

WORKDIR /work