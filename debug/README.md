# Debug Scripts

This directory contains debug and development scripts for FlickerFree.

## Scripts

- `test_detection.py` - Single image debug script for testing build plate detection algorithms

## Usage

### Test Single Image Detection

```bash
python debug/test_detection.py /path/to/image.jpg
```

This script analyzes a single image and provides detailed information about:
- Contour detection results
- Build plate candidates
- Detection confidence scores
- Processing steps for debugging

Useful for:
- Debugging detection failures
- Testing algorithm changes
- Understanding why specific images are filtered
- Optimizing detection parameters

## Development Notes

These scripts are primarily for development and debugging purposes. The main filtering system is `image_filter.py` in the root directory.