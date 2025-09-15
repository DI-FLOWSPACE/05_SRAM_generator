#!/bin/sh
podman run -it --rm \
  --hostuser verhaegs -v /home:/home \
  -w `pwd` \
  docker.io/hpretl/iic-osic-tools -s bash
