#!/bin/bash
# SimplAlgo Project Environment Setup

# Function to deactivate any conda environment
deactivate_conda() {
    if command -v conda >/dev/null 2>&1; then
        if [[ -n "$CONDA_DEFAULT_ENV" ]]; then
            echo "Deactivating conda environment: $CONDA_DEFAULT_ENV"
            conda deactivate 2>/dev/null || true
        fi
    fi
}

# Function to deactivate any virtual environment
deactivate_venv() {
    if [[ -n "$VIRTUAL_ENV" ]]; then
        echo "Deactivating virtual environment: $(basename $VIRTUAL_ENV)"
        if command -v deactivate >/dev/null 2>&1; then
            deactivate 2>/dev/null || true
        fi
        unset VIRTUAL_ENV
        unset PYTHONPATH
    fi
}

# Clean slate - remove any existing environment
deactivate_conda
deactivate_venv

# Set working directory to project root
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

# Activate our specific algo environment
if [[ -f "./algo/Scripts/activate" ]]; then
    echo "🐍 Activating SimplAlgo virtual environment..."
    source ./algo/Scripts/activate
    echo "✅ Environment activated: $(python --version) in $(which python)"
else
    echo "❌ Error: algo virtual environment not found at ./algo/Scripts/activate"
    echo "Please ensure the 'algo' virtual environment exists in this directory."
fi

# Show current environment status
if [[ -n "$VIRTUAL_ENV" ]]; then
    echo "📍 Current environment: $(basename $VIRTUAL_ENV)"
    echo "📂 Project directory: $(pwd)"
else
    echo "⚠️  No virtual environment is currently active"
fi
