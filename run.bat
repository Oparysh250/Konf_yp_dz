@echo off
python -m unittest discover -s tests -p "test_*.py" -v
if %errorlevel% neq 0 exit /b %errorlevel%

python src/cli.py < examples/physics_simulation.cfg
python src/cli.py < examples/neural_network.cfg
