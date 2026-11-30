#!/bin/bash
# Stops the sunflower started by start_flower.sh.
pkill -f "python -m [s]unflower.app"; sleep 1
pkill -f "^[t]ail -f /dev/null$"; sleep 1
pgrep -af "python -m [s]unflower.app" || echo "flower stopped"
