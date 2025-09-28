#!/usr/bin/env python3
"""
FlickerFree - Intelligent image filtering for 3D printer timelapses
Automatically removes frames from filament changes and warmup sequences
to eliminate flickering and create smooth, professional videos.

Version: 1.0.0
GitHub: https://github.com/schmacka/FlickerFree
"""

import cv2
import numpy as np
import os
import shutil
import argparse
import json
from pathlib import Path
from typing import List, Tuple, Dict, Optional
import logging
from dataclasses import dataclass
from statistics import median, stdev
import time

@dataclass
class ImageFeatures:
    """Features extracted from an image for comparison"""
    filename: str
    histogram: np.ndarray
    center_region_brightness: float
    edge_density: float
    
@dataclass
class FilterStats:
    """Statistics from filtering operation"""
    total_images: int
    filtered_images: int
    kept_images: int
    processing_time: float

class SimilarityBasedFilter:
    """Filter images based on similarity to the majority"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.logger = self._setup_logging()
        
    def _load_config(self, config_path: Optional[str]) -> Dict:
        """Load configuration from file or use defaults"""
        default_config = {
            'similarity': {
                'histogram_bins': 32,
                'edge_threshold': 50,
                'center_region_size': 0.3,  # 30% of image from center
                'outlier_threshold': 2.0,   # Standard deviations for outlier detection
            },
            'output': {
                'backup_filtered_images': True,
                'filtered_folder_suffix': '_filtered',
                'generate_report': True,
                'verbose_logging': True
            }
        }
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    import yaml
                    user_config = yaml.safe_load(f)
                    self._deep_merge(default_config, user_config)
            except Exception as e:
                print(f"Warning: Could not load config file {config_path}: {e}")
                print("Using default configuration.")
        
        return default_config
    
    def _deep_merge(self, base: Dict, override: Dict) -> None:
        """Recursively merge override dict into base dict"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.DEBUG if self.config['output']['verbose_logging'] else logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _extract_features(self, image_path: str) -> Optional[ImageFeatures]:
        """Extract features from an image for similarity comparison"""
        try:
            img = cv2.imread(image_path)
            if img is None:
                self.logger.warning(f"Could not read image: {image_path}")
                return None
            
            # Convert to different color spaces for analysis
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # 1. Color histogram (HSV for better color representation)
            hist_h = cv2.calcHist([hsv], [0], None, [self.config['similarity']['histogram_bins']], [0, 180])
            hist_s = cv2.calcHist([hsv], [1], None, [self.config['similarity']['histogram_bins']], [0, 256])
            hist_v = cv2.calcHist([hsv], [2], None, [self.config['similarity']['histogram_bins']], [0, 256])
            combined_hist = np.concatenate([hist_h.flatten(), hist_s.flatten(), hist_v.flatten()])
            
            # 2. Center region brightness (where build plate should be)
            h, w = gray.shape
            center_size = self.config['similarity']['center_region_size']
            center_h = int(h * center_size)
            center_w = int(w * center_size)
            start_y = (h - center_h) // 2
            start_x = (w - center_w) // 2
            center_region = gray[start_y:start_y + center_h, start_x:start_x + center_w]
            center_brightness = np.mean(center_region)
            
            # 3. Edge density (how much detail is in the image)
            edges = cv2.Canny(gray, self.config['similarity']['edge_threshold'], 
                             self.config['similarity']['edge_threshold'] * 2)
            edge_density = np.sum(edges > 0) / (h * w)
            
            return ImageFeatures(
                filename=os.path.basename(image_path),
                histogram=combined_hist,
                center_region_brightness=center_brightness,
                edge_density=edge_density
            )
            
        except Exception as e:
            self.logger.error(f"Error processing {image_path}: {e}")
            return None
    
    def _calculate_similarity_scores(self, features: List[ImageFeatures]) -> List[float]:
        """Calculate how similar each image is to the group median"""
        if len(features) < 3:
            return [1.0] * len(features)  # If too few images, consider all similar
        
        # Calculate median features
        center_brightness_values = [f.center_region_brightness for f in features]
        edge_density_values = [f.edge_density for f in features]
        
        median_brightness = median(center_brightness_values)
        median_edge_density = median(edge_density_values)
        
        # Calculate histogram similarities using correlation
        histogram_similarities = []
        median_histogram = np.median([f.histogram for f in features], axis=0)
        
        similarity_scores = []
        
        for feature in features:
            # Brightness similarity (normalized difference)
            brightness_diff = abs(feature.center_region_brightness - median_brightness)
            brightness_similarity = 1.0 / (1.0 + brightness_diff / 50.0)  # Normalize by typical brightness range
            
            # Edge density similarity
            edge_diff = abs(feature.edge_density - median_edge_density)
            edge_similarity = 1.0 / (1.0 + edge_diff * 100)  # Scale since edge_density is typically small
            
            # Histogram similarity using correlation
            hist_corr = cv2.compareHist(feature.histogram, median_histogram, cv2.HISTCMP_CORREL)
            hist_similarity = max(0, hist_corr)  # Correlation can be negative, clamp to 0
            
            # Combined similarity score (weighted average)
            combined_score = (brightness_similarity * 0.4 + 
                            edge_similarity * 0.3 + 
                            hist_similarity * 0.3)
            
            similarity_scores.append(combined_score)
            
            self.logger.debug(f"{feature.filename}: brightness={brightness_similarity:.3f}, "
                            f"edge={edge_similarity:.3f}, hist={hist_similarity:.3f}, "
                            f"combined={combined_score:.3f}")
        
        return similarity_scores
    
    def _identify_outliers(self, similarity_scores: List[float], filenames: List[str]) -> List[str]:
        """Identify outlier images based on similarity scores"""
        if len(similarity_scores) < 3:
            return []
        
        # Calculate statistics
        mean_score = np.mean(similarity_scores)
        std_score = np.std(similarity_scores)
        threshold = mean_score - (std_score * self.config['similarity']['outlier_threshold'])
        
        self.logger.info(f"Similarity stats: mean={mean_score:.3f}, std={std_score:.3f}, threshold={threshold:.3f}")
        
        # Find outliers (images with low similarity scores)
        outliers = []
        for score, filename in zip(similarity_scores, filenames):
            if score < threshold:
                outliers.append(filename)
                self.logger.info(f"Identified outlier: {filename} (score={score:.3f})")
        
        return outliers
    
    def process_directory(self, input_dir: str) -> FilterStats:
        """Process all images in a directory and filter out dissimilar ones"""
        start_time = time.time()
        
        input_path = Path(input_dir)
        if not input_path.exists():
            raise ValueError(f"Input directory does not exist: {input_dir}")
        
        # Find all image files
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        image_files = [
            f for f in input_path.iterdir() 
            if f.suffix.lower() in image_extensions and f.is_file()
        ]
        
        if not image_files:
            self.logger.warning(f"No image files found in {input_dir}")
            return FilterStats(0, 0, 0, time.time() - start_time)
        
        self.logger.info(f"Processing {len(image_files)} images in {input_dir}")
        
        # Extract features from all images
        all_features = []
        valid_files = []
        
        for img_file in image_files:
            self.logger.debug(f"Extracting features from {img_file.name}")
            features = self._extract_features(str(img_file))
            
            if features:
                all_features.append(features)
                valid_files.append(img_file)
            else:
                self.logger.debug(f"Skipping {img_file.name} - feature extraction failed")
        
        if len(all_features) < 3:
            self.logger.warning("Not enough valid images to perform similarity analysis")
            return FilterStats(len(image_files), 0, len(image_files), time.time() - start_time)
        
        # Calculate similarity scores
        self.logger.info("Calculating similarity scores...")
        similarity_scores = self._calculate_similarity_scores(all_features)
        
        # Identify outliers
        filenames = [f.filename for f in all_features]
        outlier_filenames = self._identify_outliers(similarity_scores, filenames)
        
        # Convert outlier filenames back to full paths
        outlier_files = []
        for img_file in valid_files:
            if img_file.name in outlier_filenames:
                outlier_files.append(img_file)
        
        # Move filtered images to separate folder
        if outlier_files and self.config['output']['backup_filtered_images']:
            self._move_filtered_images(input_path, outlier_files)
        
        # Generate report
        stats = FilterStats(
            total_images=len(image_files),
            filtered_images=len(outlier_files),
            kept_images=len(image_files) - len(outlier_files),
            processing_time=time.time() - start_time
        )
        
        if self.config['output']['generate_report']:
            self._generate_report(input_path, stats, similarity_scores, outlier_filenames)
        
        self.logger.info(f"Processing complete: {stats.kept_images}/{stats.total_images} images kept, "
                        f"{stats.filtered_images} filtered")
        
        return stats
    
    def _move_filtered_images(self, input_path: Path, filtered_files: List[Path]) -> None:
        """Move filtered images to a separate folder"""
        filtered_dir = input_path.parent / f"{input_path.name}{self.config['output']['filtered_folder_suffix']}"
        filtered_dir.mkdir(exist_ok=True)
        
        for file in filtered_files:
            dest_path = filtered_dir / file.name
            try:
                shutil.move(str(file), str(dest_path))
                self.logger.debug(f"Moved {file.name} to {filtered_dir.name}/")
            except Exception as e:
                self.logger.error(f"Failed to move {file.name}: {e}")
        
        self.logger.info(f"Moved {len(filtered_files)} filtered images to {filtered_dir}")
    
    def _generate_report(self, input_path: Path, stats: FilterStats, 
                        similarity_scores: List[float], outlier_filenames: List[str]) -> None:
        """Generate processing report"""
        report = {
            'timestamp': str(time.time()),
            'input_directory': str(input_path),
            'statistics': {
                'total_images': stats.total_images,
                'filtered_images': stats.filtered_images,
                'kept_images': stats.kept_images,
                'filter_percentage': round((stats.filtered_images / stats.total_images * 100), 2) if stats.total_images > 0 else 0,
                'processing_time_seconds': round(stats.processing_time, 2)
            },
            'similarity_analysis': {
                'mean_similarity': round(np.mean(similarity_scores), 3),
                'std_similarity': round(np.std(similarity_scores), 3),
                'min_similarity': round(min(similarity_scores), 3),
                'max_similarity': round(max(similarity_scores), 3)
            },
            'filtered_images': outlier_filenames,
            'configuration': self.config
        }
        
        report_path = input_path / 'filtering_report.json'
        try:
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            self.logger.info(f"Report saved to {report_path}")
        except Exception as e:
            self.logger.error(f"Failed to save report: {e}")

def main():
    """Main command line interface"""
    try:
        from __version__ import __version__
        version_info = f" (v{__version__})"
    except ImportError:
        version_info = ""
    
    parser = argparse.ArgumentParser(
        description=f'FlickerFree{version_info} - Filter timelapse images based on similarity analysis',
        epilog='GitHub: https://github.com/schmacka/FlickerFree'
    )
    parser.add_argument('input_dir', help='Directory containing images to filter')
    parser.add_argument('--config', '-c', help='Path to configuration file')
    parser.add_argument('--dry-run', action='store_true', help='Analyze images but don\'t move any files')
    parser.add_argument('--verbose', '-v', action='store_true', help='Enable verbose logging')
    parser.add_argument('--version', action='version', version=f'FlickerFree {version_info.strip(" ()")}')
    
    args = parser.parse_args()
    
    try:
        # Create image filter
        image_filter = SimilarityBasedFilter(args.config)
        
        # Override verbosity if specified
        if args.verbose:
            image_filter.config['output']['verbose_logging'] = True
            image_filter.logger.setLevel(logging.DEBUG)
        
        # Override file moving if dry run
        if args.dry_run:
            image_filter.config['output']['backup_filtered_images'] = False
            print("DRY RUN MODE - No files will be moved")
        
        # Process directory
        stats = image_filter.process_directory(args.input_dir)
        
        # Print summary
        print(f"\nProcessing Summary:")
        print(f"  Total images: {stats.total_images}")
        print(f"  Filtered out: {stats.filtered_images}")
        print(f"  Kept for timelapse: {stats.kept_images}")
        print(f"  Processing time: {stats.processing_time:.2f} seconds")
        
        if stats.total_images > 0:
            filter_rate = (stats.filtered_images / stats.total_images) * 100
            print(f"  Filter rate: {filter_rate:.1f}%")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1

if __name__ == '__main__':
    exit(main())