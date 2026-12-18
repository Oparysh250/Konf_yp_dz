#!/usr/bin/env bash
set -e

echo "Running unit tests..."
python3 -m unittest discover -s tests -p "test_*.py" -v

echo "Running example 1: physics simulation..."
python3 src/cli.py < examples/physics_simulation.cfg

echo "Running example 2: neural network..."
python3 src/cli.py < examples/neural_network.cfg
