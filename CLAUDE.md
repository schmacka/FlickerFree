# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

TimeLapser is an automated timelapse creation system for 3D printing projects using Home Assistant automation. The system integrates with Bambu Lab 3D printers to automatically capture photos during printing and create timelapse videos when prints finish.

## Architecture

The system consists of four main components:

1. **Home Assistant Automations** (YAML files)
   - `automation_trigger_photo.yaml` - Triggers photo capture during printing
   - `automation_print_finished.yaml` - Handles post-print processing and notifications


2. **External Webcam** (Raspberry Pi connected)
   - **Add-on**: [MJPEG Streamer Camera](https://github.com/fredrikbaberg/ha-3dprinter-addons/tree/main/camera-mjpg-streamer)
   - **Configuration**: `input_uvc.so -n -r 1920x1080 -f 30`
   - **Resolution**: 1920x1080 @ 30fps
   - **Integration**: Provides webcam image feed to Home Assistant for timelapse capture

3. **Video Processing Script** (Shell script)
   - `do_timelapse.sh` - Creates timelapse videos from captured photos using FFmpeg



## Key Components

### Photo Capture Automation
- **File**: `automation_trigger_photo.yaml`
- **Trigger**: `binary_sensor.minitrigger_timelapse_trigger` state change to "on"
- **Hardware Setup**: Reed sensor mounted to A1 printer frame, magnet mounted to printhead
- **Mechanism**: When printhead moves all the way left, magnet activates reed sensor
- **Action**: Camera snapshot saved to `/media/snapshots/{task_name}/{timestamp}.jpg`
- **Camera Device**: Bambu Lab A1 camera (device_id: 950b4ad2863188ddddd95c3cdda2cccd)

### Print Completion Automation
- **File**: `automation_print_finished.yaml` 
- **Trigger**: Bambu Lab printer `event_print_finished`
- **Actions**: 
  - Mobile notification with camera snapshot
  - Execute timelapse creation script via `shell_command.do_timelapse`
  - Optional TTS announcement (currently disabled)
  - Turn off printer lights

### Video Processing
- **File**: `do_timelapse.sh`
- **Input**: JPEG snapshots in `/media/snapshots/*/` subdirectories
- **Output**: Two timelapse formats:
  - High framerate (40fps): `{folder_name}-timelapse.mp4`
  - Low framerate (6fps): `{folder_name}-timelapse_6.mp4`
- **Processing**: Uses FFmpeg with H.264 encoding and YUV420p pixel format

## File Organization

The system organizes timelapse files in the parent `/Timelapse/` directory:
- `A1 copy/` - Raw AVI files from printer
- `Hochzeitsgeschenk/`, `ausmisten/` - Project-specific folders
- `uploaded/` - Finalized timelapse videos ready for social media
- `tbd/`, `not used/` - Organizational folders for file management

## Common Commands

### Testing the Timelapse Script
```bash
# Make script executable (if needed)
chmod +x do_timelapse.sh

# Test timelapse creation manually
./do_timelapse.sh
```

### FFmpeg Video Processing
The script uses two FFmpeg commands for different output formats:
```bash
# High quality, high framerate
ffmpeg -pattern_type glob -i "$subdir/*.jpg" -c:v libx264 -r 40 -pix_fmt yuv420p -crf 28 -preset slow -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p" -color_range 2 -movflags +faststart "$output_high.mp4"

# Lower framerate for social media
ffmpeg -pattern_type glob -i "$subdir/*.jpg" -c:v libx264 -r 6 -pix_fmt yuv420p -framerate 6 "$output_low.mp4"
```

## Home Assistant Integration

### Required Entities
- `binary_sensor.minitrigger_timelapse_trigger` - Reed sensor trigger (ESPHome device)
- `sensor.a1_task_name` - Current print job name
- `camera.a1_cam` - Bambu Lab A1 camera
- `notify.mobile_app_megatron` - Mobile notification service
- `shell_command.do_timelapse` - Shell command to execute timelapse script

### Device Integration
- **Bambu Lab Printer**: device_id `37ba27c6fa71da19fdbfa6768483ca86`
- **Camera**: device_id `950b4ad2863188ddddd95c3cdda2cccd`
- **ESPHome MiniTrigger**: ESP8266-based device with reed sensor on GPIO14

## ESPHome Hardware Configuration

### MiniTrigger Device
- **File**: `esphome.yaml`
- **Platform**: ESP8266 (board: esp01_1m)
- **Reed Sensor**: Connected to GPIO14 with INPUT_PULLUP mode
- **Purpose**: Detects printhead position to trigger photo capture
- **Physical Setup**: 
  - Reed sensor mounted to printer frame at leftmost printhead position
  - Magnet attached to printhead assembly
  - Activates when printhead moves to far left position during printing

## File Paths and Storage

- **Snapshot Storage**: `/media/snapshots/{task_name}/`
- **Archive Path**: `/media/timelapse/archive/` (commented out in current version)
- **Output Videos**: Created in the same `/media/snapshots/` directory

## Workflow

1. **Print starts** → Reed sensor detects printhead at leftmost position → ESPHome triggers Home Assistant
2. **Photo capture** → Camera snapshot taken and saved with timestamp to task-named folder
3. **Print continues** → Reed sensor continues triggering photos each time printhead reaches left position
4. **Print finishes** → Bambu Lab fires completion event → Mobile notification sent
5. **Video processing** → Timelapse script executes → FFmpeg processes photos → Videos created
6. **Organization** → Manual sorting into appropriate folders for social media upload

## Development Notes

- The system currently has cleanup/archival features commented out in `do_timelapse.sh`
- TTS announcement is disabled in the print completion automation
- The script runs FFmpeg processes in parallel using background execution (&)
- Video scaling ensures even dimensions required for H.264 encoding

## Known Issues

### Photo Trigger Timing Problem
**Issue**: Reed sensor triggers during unwanted events causing inconsistent timelapse quality:
- Warmup process movements trigger photos before printing starts
- Filament changes in multi-color prints cause additional triggers
- Build plate position varies between shots, creating flickering in timelapse videos

**Recommended Solutions**:

1. **Print State Integration** (Preferred):
   - Add condition to `automation_trigger_photo.yaml` to only trigger when printer state is "printing"
   - Use Bambu Lab integration sensor like `sensor.a1_print_status` or equivalent
   - Example condition: `state: 'printing'` in automation conditions

2. **Time-based Filtering**:
   - Add delay/cooldown period between photo captures
   - Implement template condition to ignore triggers within X seconds of print start
   - Use `last_triggered` attribute to prevent rapid successive photos

3. **Enhanced Hardware Setup**:
   - Move reed sensor to trigger only during actual layer changes
   - Consider Z-axis position sensor instead of X-axis printhead position
   - Add second sensor to confirm build plate is in correct position

4. **Smart Filtering Logic**:
   - Implement Home Assistant template to track print progress percentage
   - Only capture photos when progress is increasing (actual printing vs. maintenance)
   - Filter out photos taken during first few minutes of "print start"

5. **Computer Vision Post-Processing** (Advanced):
   - Analyze captured photos to detect build plate position consistency
   - Automatically remove images where build plate is not in standard position
   - Use OpenCV or similar library to detect bed edges/corners as reference points
   - Filter out outlier images before FFmpeg processing

**Immediate Fix**: Add print status condition to automation_trigger_photo.yaml:
```yaml
conditions:
  - condition: state
    entity_id: sensor.a1_print_status  # or equivalent print state sensor
    state: 'printing'
```

### Computer Vision Implementation Ideas

**Pre-processing Script**: Create a Python script that runs before FFmpeg processing:

```python
# Example approach for build plate position detection
import cv2
import os
import numpy as np

def detect_bed_position(image_path):
    """Detect build plate corners/edges to determine consistency"""
    img = cv2.imread(image_path)
    # Convert to grayscale and detect edges
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    # Find build plate rectangular contour
    # Return position coordinates for comparison
    
def filter_inconsistent_images(snapshot_dir):
    """Remove images where build plate position is outlier"""
    # Analyze all images in directory
    # Calculate standard bed position
    # Remove images that deviate significantly
    # Could be integrated into do_timelapse.sh
```

**Integration Points**:
- Modify `do_timelapse.sh` to call Python filter script before FFmpeg
- Add dependency installation commands for OpenCV/PIL
- Optionally move filtered images to separate folder instead of deleting