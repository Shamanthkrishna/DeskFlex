#!/bin/bash

echo "===================================="
echo "   DeskFlex Demo - Quick Start"
echo "===================================="
echo ""
echo "Starting DeskFlex demo..."
echo ""
echo "You will see:"
echo "1. A notification window (click 'Start')"
echo "2. A stretch session window with exercise images"
echo ""

python3 run_deskflex.py --mode demo

echo ""
echo "Demo completed!"
echo "Press any key to close..."
read -n 1
