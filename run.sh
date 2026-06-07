#!/bin/bash
# Game of Life launcher wrapper — activates the mamba environment and runs the game.
exec /home/snotacus/.local/miniconda/envs/game-of-life/bin/python /home/snotacus/game-of-life/main.py "$@"
