# SimplAlgo Project Environment Auto-Activation
# This script ensures the correct virtual environment is activated

# Only run if we're in the SimplAlgo project directory
if [[ "$(basename $(pwd))" == "SimplAlgo" && -f "./activate_env.sh" ]]; then
    source ./activate_env.sh
fi
