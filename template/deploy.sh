#!/usr/bin/env bash

HOST="your-hostname"
REMOTE_DIR="your/destination/project-directory"
FILES="deploy_files.txt"

rsync -azt \
  --stats \
  --info=progress2 \
  --human-readable \
  --files-from="$FILES" \
  . "$HOST:$REMOTE_DIR"