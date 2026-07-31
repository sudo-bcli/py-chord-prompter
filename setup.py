import subprocess
import sys
import os

# Environment setup helper for local development.
# This file remains a setup wizard for contributors.
# Project packaging metadata lives in pyproject.toml.

def run_command(command, description):
    print(f"🔄 {description}...")
    try:
        subprocess.run(command, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during: {description}")
        sys.exit(1)

def main():
    print("==============================================")
    print("🎹 Welcome to the PyChordPrompter Setup Wizard 🎹")
    print("==============================================\n")

    # 1. Create Virtual Environment
    if not os.path.exists(".venv"):
        run_command(f'"{sys.executable}" -m venv .venv', "Creating virtual environment (.venv)")
    else:
        print("ℹ️  Virtual environment already exists. Skipping creation.")

    # 2. Determine correct path to binaries inside the virtual environment
    if os.name == "nt":  # Windows
        pip_path = os.path.join(".venv", "Scripts", "pip")
        python_path = os.path.join(".venv", "Scripts", "python")
    else:  # macOS / Linux
        pip_path = os.path.join(".venv", "bin", "pip")
        python_path = os.path.join(".venv", "bin", "python")

    # 3. Upgrade pip using the python -m module syntax to bypass the Windows file lock
    run_command(f'"{python_path}" -m pip install --upgrade pip', "Upgrading pip inside virtual environment")

    # 4. Install requirements.txt
    if os.path.exists("requirements.txt"):
        run_command(f'"{pip_path}" install -r requirements.txt', "Installing dependencies from requirements.txt")
    else:
        print("❌ Error: requirements.txt not found. Cannot install libraries.")
        sys.exit(1)

    print("\n" + "="*46)
    print("✅ SETUP SUCCESSFUL! Your environment is ready.")
    print("="*46)
    print("\nTo start your practice session, run:")
    print(f"👉 {python_path} player.py songs/于是.json")
    print("==============================================\n")

if __name__ == "__main__":
    main()
