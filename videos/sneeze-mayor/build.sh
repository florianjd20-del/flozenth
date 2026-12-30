#!/bin/sh
# build.sh <workdir> <node_modules with three + esbuild>: bundles main.js into <workdir>/bundle.js
set -e; cd "$(dirname "$0")"; mkdir -p "$1/src"; cp *.js "$1/src/"; cp -r fonts "$1/"; cp "$1/words.json" "$1/src/"; ln -sfn "$2" "$1/node_modules"
"$2/@esbuild/linux-x64/bin/esbuild" "$1/src/main.js" --bundle --format=iife --outfile="$1/bundle.js" --log-level=warning
