# Social Watch

A Python automation tool that uses the [Smooth API](https://www.smooth.dev/) to automate tasks on X (Twitter), such as searching for profiles, following users, and more.

## Prerequisites

- Python 3.12 or higher
- A Smooth API key (get one from [Smooth.dev](https://www.smooth.dev/))
- [just](https://github.com/casey/just) command runner (optional, for shortcuts)

## Installation

1. Clone or download this repository

2. Create a virtual environment:
```bash
python -m venv .venv
```

3. Activate the virtual environment:
```bash
source .venv/bin/activate  # On macOS/Linux
# or
.venv\Scripts\activate  # On Windows
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your Smooth API key:
```
SMOOTH_API_KEY=cmzr-YOUR_API_KEY
```

## Usage

### Step 1: Create profile and log in

```bash
just create-profile
# or: python step1_create_profile.py
```

This creates a Smooth browser profile for X and gives you a URL to log in. Open the URL in your browser and log in to your X account.

### Step 2: Run the automation task

```bash
just run-task
# or: python step2_run_task.py
```

This runs the configured automation task using your authenticated profile.

### Helper commands

```bash
# List all Smooth browser profiles
just list-profiles
# or: python helpers/list_profiles.py

# Delete specific profiles by ID
just delete-profiles profile_id_1 profile_id_2
# or: python helpers/delete_profiles.py profile_id_1 profile_id_2

# Delete all profiles (will prompt for confirmation)
just delete-all-profiles
# or: python helpers/delete_profiles.py --all
```

## Project Structure

```
social_watch/
├── .env.example                # Example environment variables
├── .gitignore
├── justfile                    # Command shortcuts
├── requirements.txt
├── README.md
├── step1_create_profile.py     # Step 1: Create X profile & login
├── step2_run_task.py           # Step 2: Run X automation task
└── helpers/
    ├── list_profiles.py        # List all Smooth profiles
    └── delete_profiles.py      # Delete Smooth profiles
```

## Dependencies

- `smooth-py` - Smooth API Python client
- `python-dotenv` - Environment variable management

## Notes

- The scripts require manual login to X for security purposes
- Make sure to comply with X's terms of service when using automation tools
- Keep your Smooth API key secure and never commit it to version control
