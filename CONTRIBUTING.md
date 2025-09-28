# Contributing to FlickerFree

Thank you for your interest in contributing to FlickerFree! This document provides guidelines for ```
FlickerFree/
├── image_filter.py              # Core filtering logic
│   ├── SimilarityBasedFilter     # Main filtering classributing to the project.

## 🎯 Ways to Contribute

- **Bug Reports**: Help us identify and fix issues
- **Feature Requests**: Suggest new functionality or improvements
- **Code Contributions**: Submit bug fixes, new features, or optimizations
- **Documentation**: Improve README files, add examples, or create tutorials
- **Testing**: Test the system with different printer setups and report results

## 🚀 Getting Started

### Prerequisites

1. Python 3.9 or higher
2. Git for version control
3. Basic understanding of computer vision concepts (for algorithm contributions)
4. Familiarity with Home Assistant (for integration contributions)

### Development Setup

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/yourusername/FlickerFree.git
   cd FlickerFree
   ```
3. Install dependencies:
   ```bash
   pip install opencv-python numpy pillow pyyaml scipy
   ```
4. Create a branch for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 📝 Code Style Guidelines

### Python Code

- Follow PEP 8 style guidelines
- Use descriptive variable and function names
- Add docstrings to classes and functions
- Include type hints where appropriate
- Keep functions focused and small

### Example:

```python
def calculate_similarity_score(image1: np.ndarray, image2: np.ndarray) -> float:
    """
    Calculate similarity score between two images using histogram correlation.
    
    Args:
        image1: First image as numpy array
        image2: Second image as numpy array
        
    Returns:
        Similarity score between 0.0 and 1.0
    """
    # Implementation here
    pass
```

### YAML Configuration

- Use consistent indentation (2 spaces)
- Include comments for complex configurations
- Follow Home Assistant naming conventions for automation files

## 🧪 Testing

### Before Submitting

1. Test your changes with various image sets
2. Ensure existing functionality still works
3. Test with different configuration values
4. Verify Home Assistant integration (if applicable)

### Test Cases

Consider testing with:
- Different printer types and bed configurations
- Various lighting conditions
- Different image resolutions
- Edge cases (very few images, corrupted images, etc.)

## 📋 Pull Request Process

1. **Create a descriptive title** that summarizes the changes
2. **Fill out the PR template** with detailed information
3. **Include tests** for new functionality
4. **Update documentation** if needed
5. **Ensure CI passes** (when available)

### PR Title Format

- `feat: add new filtering algorithm for circular build plates`
- `fix: handle corrupted image files gracefully`
- `docs: update Home Assistant integration guide`
- `refactor: optimize similarity calculation performance`

## 🐛 Bug Reports

When reporting bugs, please include:

- **Environment details**: OS, Python version, dependency versions
- **Configuration**: Your config.yaml settings
- **Steps to reproduce**: Clear, step-by-step instructions
- **Expected vs actual behavior**
- **Sample images**: If possible, provide problematic images
- **Logs**: Include any error messages or debug output

## 💡 Feature Requests

When suggesting features:

- **Describe the problem** you're trying to solve
- **Explain your proposed solution** in detail
- **Consider alternatives** and explain why your approach is best
- **Think about implementation** - is it feasible?
- **Consider impact** - how does it affect existing users?

## 🏗️ Architecture Overview

Understanding the system architecture helps with contributions:

```
TimeLapser/
├── image_filter_v2.py          # Core filtering logic
│   ├── SimilarityBasedFilter   # Main filtering class
│   ├── histogram_correlation   # Image comparison
│   ├── brightness_analysis     # Center region analysis
│   └── statistical_outlier     # Anomaly detection
├── config.yaml                 # User configuration
├── home-assistant/             # HA integration
└── esphome/                    # Camera configuration
```

### Key Components

- **Image Analysis**: OpenCV-based computer vision processing
- **Statistical Processing**: NumPy/SciPy for outlier detection
- **Configuration Management**: YAML-based settings
- **Integration Layer**: Home Assistant and ESPHome connectors

## 📚 Documentation

### README Updates

- Keep language clear and beginner-friendly
- Include practical examples
- Update screenshots when UI changes
- Maintain consistent formatting

### Code Documentation

- Document complex algorithms with inline comments
- Explain non-obvious parameter choices
- Include examples in docstrings
- Update type hints when changing function signatures

## 🤝 Community Guidelines

- **Be respectful**: Treat all contributors with kindness and respect
- **Be patient**: Remember that everyone has different experience levels
- **Be constructive**: Provide helpful feedback and suggestions
- **Be collaborative**: Work together to find the best solutions

## 📞 Getting Help

- **GitHub Discussions**: For general questions and ideas
- **Issues**: For specific bugs or feature requests
- **Code Review**: During the PR process for technical guidance

## 🎉 Recognition

All contributors will be recognized in:
- GitHub contributor list
- Release notes for significant contributions
- README acknowledgments for major features

Thank you for helping make FlickerFree better for the 3D printing community!