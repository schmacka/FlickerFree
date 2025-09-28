# Home Assistant Integration

This directory contains the Home Assistant automation files and timelapse processing script for the FlickerFree system.

## Files

- `automation_print_finished.yaml` - Automation that triggers when a 3D print is completed
- `automation_trigger_photo.yaml` - Automation for triggering timelapse photos during printing
- `do_timelapse.sh` - Shell script that processes images and creates timelapse videos

## Setup

1. Copy the automation files to your Home Assistant `config/automations` directory
2. Copy `do_timelapse.sh` to your Home Assistant server (e.g., `/config/scripts/`)
3. Add the shell command to your `configuration.yaml`:
   ```yaml
   shell_command:
     do_timelapse: '/config/scripts/do_timelapse.sh'
   ```
4. Modify the entity names to match your specific 3D printer setup
5. Update file paths to match your media storage location
6. Restart Home Assistant to load the new automations

## Configuration

Make sure to update the following in the automation files:
- Printer entity names
- File paths for image storage
- Notification targets
- Any printer-specific triggers or conditions
