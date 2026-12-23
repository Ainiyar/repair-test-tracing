#!/bin/bash
set -eu
root=$1;d=$2;shift 2
extra=()
if [[ "$d" == "cp37" ]];then extra=(--ro-bind "$PWD/py37" /py37);fi
exec timeout 1800 bwrap --unshare-all --new-session --die-with-parent --cap-drop ALL --clearenv --ro-bind "$PWD/more" /more --ro-bind "$PWD/localhosts" /etc/hosts --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp --ro-bind "$PWD/$d" /deps "${extra[@]}" --bind "$PWD/$root" /case --chdir /case --setenv HOME /tmp --setenv PATH /usr/bin:/bin --setenv LANG C.UTF-8 --setenv PYTHONPATH /case/src:/case:/deps:/more --setenv PYTEST_DISABLE_PLUGIN_AUTOLOAD 1 --setenv AIOHTTP_NO_EXTENSIONS 1 --setenv PYTHONDONTWRITEBYTECODE 1 "$@"
