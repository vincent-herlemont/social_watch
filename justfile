# Show all available commands (default when running 'just' with no arguments)
_default:
    @just --list

# Create X profile and get login URL
create-profile:
    python step1_create_profile.py

# Run automation task (after logging in)
run-task:
    python step2_run_task.py

# List all Smooth browser profiles
list-profiles:
    python helpers/list_profiles.py

# Delete specific profiles by ID
delete-profiles *IDS:
    python helpers/delete_profiles.py {{IDS}}

# Delete all profiles (will prompt for confirmation)
delete-all-profiles:
    python helpers/delete_profiles.py --all

# Monitor feeds for new posts
monitor-feeds:
    python main.py

# Run tests
test:
    pytest

# Format code
format:
    ruff format .

# Lint code
lint:
    ruff check .
