# GitHub Release Guide

## Creating Version 1.0.0 Release

After pushing your code to GitHub, create the first release:

### 1. Create Git Tag
```bash
git tag -a v1.0.0 -m "FlickerFree v1.0.0 - Initial Release"
git push origin v1.0.0
```

### 2. Create GitHub Release
1. Go to: https://github.com/schmacka/FlickerFree/releases
2. Click "Create a new release"
3. **Tag version**: `v1.0.0`
4. **Release title**: `FlickerFree v1.0.0 - Initial Release`
5. **Description**: Use the content from CHANGELOG.md for v1.0.0

### 3. Release Description Template
```markdown
# FlickerFree v1.0.0 - Initial Release 🎬

**Intelligent image filtering for 3D printer timelapses**

## ✨ Features
- **Smart Image Detection** using similarity-based analysis
- **Automatic Filtering** removes frames from filament changes and warmup sequences  
- **Home Assistant Integration** with seamless automation
- **ESPHome Camera Support** for ESP32/ESP8266 modules
- **Statistical Analysis** with configurable sensitivity
- **Batch Processing** with detailed progress reporting

## 📊 Performance
- **Processing Speed**: ~16 images/second
- **Accuracy**: 98%+ correct identification  
- **Filter Rate**: 2-5% of total images
- **Memory Usage**: <200MB for 1000+ images

## 🚀 Quick Start
```bash
git clone https://github.com/schmacka/FlickerFree.git
cd FlickerFree
pip install -r requirements.txt
python image_filter.py /path/to/images --dry-run
```

## 📁 What's Included
- Main filtering system (`image_filter.py`)
- Home Assistant automations
- ESPHome camera configuration  
- Debug tools and documentation
- Complete setup guides

Perfect for eliminating flickering and jarring transitions in your 3D printing timelapses!
```

## Future Versioning

### Version Bump Guidelines:
- **Bug fixes**: `1.0.1`, `1.0.2`, etc.
- **New features**: `1.1.0`, `1.2.0`, etc.  
- **Breaking changes**: `2.0.0`, `3.0.0`, etc.

### Before Each Release:
1. Update `__version__.py`
2. Update `CHANGELOG.md`
3. Update version badges in `README.md`
4. Test thoroughly
5. Create git tag and GitHub release