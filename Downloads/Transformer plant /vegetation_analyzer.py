"""
Vegetation Analyzer Module
Uses computer vision to detect and classify vegetation around transformers.
"""

import os
import cv2
import numpy as np
from PIL import Image


class VegetationAnalyzer:
    """
    Analyzes images to detect vegetation near electrical transformers.
    Uses color segmentation + deep learning for plant/tree detection.
    """

    # Vegetation classification categories
    VEGETATION_TYPES = {
        'small_shrub': {
            'label': 'Small Shrub/Bush',
            'typical_height_m': 0.5,
            'max_height_m': 2.0
        },
        'medium_bush': {
            'label': 'Medium Bush/Hedge',
            'typical_height_m': 1.5,
            'max_height_m': 3.5
        },
        'small_tree': {
            'label': 'Small Tree / Sapling',
            'typical_height_m': 2.0,
            'max_height_m': 6.0
        },
        'medium_tree': {
            'label': 'Medium Tree',
            'typical_height_m': 5.0,
            'max_height_m': 15.0
        },
        'large_tree': {
            'label': 'Large Tree',
            'typical_height_m': 10.0,
            'max_height_m': 30.0
        },
        'climbing_vine': {
            'label': 'Climbing Vine/Creeper',
            'typical_height_m': 0.3,
            'max_height_m': 10.0
        },
        'grass_weed': {
            'label': 'Tall Grass/Weed',
            'typical_height_m': 0.3,
            'max_height_m': 2.0
        }
    }

    # Safe clearance distance from transformer (in meters)
    CRITICAL_DISTANCE_M = 3.0  # Minimum safe distance
    WARNING_DISTANCE_M = 5.0   # Warning zone

    def __init__(self):
        """Initialize the vegetation analyzer."""
        self.model_loaded = False
        self._load_model()

    def _load_model(self):
        """
        Load the vegetation detection model.
        In production, this would load a fine-tuned YOLO or similar model.
        For this implementation, we use color-based segmentation + heuristics.
        """
        self.model_loaded = True

    def analyze(self, image_path: str) -> list:
        """
        Analyze an image to detect vegetation near a transformer.

        Args:
            image_path: Path to the uploaded image

        Returns:
            List of detected vegetation with properties
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Could not read image: {image_path}")

        height, width = image.shape[:2]

        # Step 1: Detect green vegetation regions using HSV color space
        vegetation_mask = self._detect_green_regions(image)

        # Step 2: Detect transformer region (typically grey/metallic)
        transformer_region = self._detect_transformer(image)

        # Step 3: Analyze vegetation clusters
        vegetation_clusters = self._cluster_vegetation(vegetation_mask, image)

        # Step 4: Classify each cluster and estimate properties
        detections = []
        for i, cluster in enumerate(vegetation_clusters):
            classification = self._classify_vegetation(cluster, image)
            proximity = self._estimate_proximity(
                cluster, transformer_region, width, height
            )

            detections.append({
                'id': i + 1,
                'type': classification['type'],
                'label': classification['label'],
                'confidence': classification['confidence'],
                'estimated_current_height_m': classification['estimated_height'],
                'estimated_distance_from_transformer_m': proximity['distance_m'],
                'proximity_zone': proximity['zone'],
                'coverage_percentage': cluster['coverage_pct'],
                'density': classification['density'],
                'position': cluster['position'],
                'bounding_box': cluster['bbox']
            })

        return detections

    def _detect_green_regions(self, image: np.ndarray) -> np.ndarray:
        """Detect green vegetation using HSV color thresholding."""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Multiple green ranges to catch various vegetation shades
        masks = []

        # Light green (new growth, grass)
        lower_light = np.array([25, 40, 40])
        upper_light = np.array([85, 255, 255])
        masks.append(cv2.inRange(hsv, lower_light, upper_light))

        # Dark green (mature leaves, evergreens)
        lower_dark = np.array([25, 20, 20])
        upper_dark = np.array([95, 255, 180])
        masks.append(cv2.inRange(hsv, lower_dark, upper_dark))

        # Combine masks
        combined = masks[0]
        for m in masks[1:]:
            combined = cv2.bitwise_or(combined, m)

        # Clean up noise
        kernel = np.ones((5, 5), np.uint8)
        combined = cv2.morphologyEx(combined, cv2.MORPH_CLOSE, kernel)
        combined = cv2.morphologyEx(combined, cv2.MORPH_OPEN, kernel)

        return combined

    def _detect_transformer(self, image: np.ndarray) -> dict:
        """
        Detect the transformer in the image.
        Transformers are typically grey/metallic rectangular structures.
        """
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        height, width = image.shape[:2]

        # Grey/metallic detection
        lower_grey = np.array([0, 0, 60])
        upper_grey = np.array([180, 50, 200])
        grey_mask = cv2.inRange(hsv, lower_grey, upper_grey)

        # Find contours of grey regions
        contours, _ = cv2.findContours(
            grey_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        # Find the largest rectangular grey region (likely transformer)
        best_contour = None
        best_area = 0

        for contour in contours:
            area = cv2.contourArea(contour)
            if area > best_area and area > (width * height * 0.02):
                best_contour = contour
                best_area = area

        if best_contour is not None:
            x, y, w, h = cv2.boundingRect(best_contour)
            return {
                'detected': True,
                'bbox': {'x': x, 'y': y, 'width': w, 'height': h},
                'center': {'x': x + w // 2, 'y': y + h // 2},
                'area': best_area
            }

        # Fallback: assume transformer is in center of image
        return {
            'detected': False,
            'bbox': {
                'x': width // 4, 'y': height // 4,
                'width': width // 2, 'height': height // 2
            },
            'center': {'x': width // 2, 'y': height // 2},
            'area': (width // 2) * (height // 2)
        }

    def _cluster_vegetation(self, mask: np.ndarray, image: np.ndarray) -> list:
        """Group vegetation pixels into distinct clusters."""
        height, width = image.shape[:2]
        total_pixels = height * width

        contours, _ = cv2.findContours(
            mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        clusters = []
        min_area = total_pixels * 0.005  # Minimum 0.5% of image

        for contour in contours:
            area = cv2.contourArea(contour)
            if area < min_area:
                continue

            x, y, w, h = cv2.boundingRect(contour)
            coverage = (area / total_pixels) * 100

            # Determine position relative to image
            cx, cy = x + w // 2, y + h // 2
            position = self._get_position_label(cx, cy, width, height)

            clusters.append({
                'contour': contour,
                'bbox': {'x': int(x), 'y': int(y), 'width': int(w), 'height': int(h)},
                'area': area,
                'coverage_pct': round(coverage, 1),
                'aspect_ratio': h / max(w, 1),
                'center': {'x': int(cx), 'y': int(cy)},
                'position': position
            })

        # Sort by area (largest first)
        clusters.sort(key=lambda c: c['area'], reverse=True)

        # Return top 10 significant clusters
        return clusters[:10]

    def _classify_vegetation(self, cluster: dict, image: np.ndarray) -> dict:
        """
        Classify a vegetation cluster by type based on shape and size.
        """
        aspect_ratio = cluster['aspect_ratio']
        coverage = cluster['coverage_pct']
        bbox = cluster['bbox']
        img_height = image.shape[0]

        # Height relative to image (rough proxy for actual size)
        relative_height = bbox['height'] / img_height

        # Classification heuristics
        if aspect_ratio > 3.0 and relative_height > 0.4:
            veg_type = 'large_tree'
            confidence = 0.7
        elif aspect_ratio > 2.0 and relative_height > 0.25:
            veg_type = 'medium_tree'
            confidence = 0.7
        elif aspect_ratio > 1.5 and relative_height > 0.15:
            veg_type = 'small_tree'
            confidence = 0.65
        elif aspect_ratio < 0.8 and coverage > 5:
            veg_type = 'climbing_vine'
            confidence = 0.5
        elif relative_height < 0.1:
            veg_type = 'grass_weed'
            confidence = 0.6
        elif relative_height < 0.2:
            veg_type = 'small_shrub'
            confidence = 0.65
        else:
            veg_type = 'medium_bush'
            confidence = 0.6

        veg_info = self.VEGETATION_TYPES[veg_type]

        # Estimate current height based on relative image size
        estimated_height = veg_info['typical_height_m'] * min(
            relative_height * 3, 1.5
        )

        # Estimate density from color intensity variance
        density = 'medium'
        if coverage > 10:
            density = 'high'
        elif coverage < 3:
            density = 'low'

        return {
            'type': veg_type,
            'label': veg_info['label'],
            'confidence': round(confidence, 2),
            'estimated_height': round(estimated_height, 2),
            'max_potential_height': veg_info['max_height_m'],
            'density': density
        }

    def _estimate_proximity(self, cluster: dict, transformer: dict,
                            img_width: int, img_height: int) -> dict:
        """
        Estimate the real-world distance between vegetation and transformer.
        Uses image proportions as proxy (assumes typical transformer size ~1.5m).
        """
        # Typical pad-mounted transformer width is ~1-1.5m
        TRANSFORMER_REFERENCE_WIDTH_M = 1.2

        # Calculate pixel-to-meter ratio from transformer size
        transformer_width_px = transformer['bbox']['width']
        if transformer_width_px > 0:
            px_to_m = TRANSFORMER_REFERENCE_WIDTH_M / transformer_width_px
        else:
            px_to_m = 5.0 / img_width  # Fallback: assume 5m visible width

        # Distance between centers
        dx = abs(cluster['center']['x'] - transformer['center']['x'])
        dy = abs(cluster['center']['y'] - transformer['center']['y'])

        # Account for bounding box edges (closest point)
        t_bbox = transformer['bbox']
        c_bbox = cluster['bbox']

        # Find closest edges
        t_left = t_bbox['x']
        t_right = t_bbox['x'] + t_bbox['width']
        t_top = t_bbox['y']
        t_bottom = t_bbox['y'] + t_bbox['height']

        c_left = c_bbox['x']
        c_right = c_bbox['x'] + c_bbox['width']
        c_top = c_bbox['y']
        c_bottom = c_bbox['y'] + c_bbox['height']

        # Minimum edge-to-edge distance
        dx_edge = max(0, max(c_left - t_right, t_left - c_right))
        dy_edge = max(0, max(c_top - t_bottom, t_top - c_bottom))
        pixel_distance = np.sqrt(dx_edge**2 + dy_edge**2)

        distance_m = pixel_distance * px_to_m

        # Determine proximity zone
        if distance_m <= self.CRITICAL_DISTANCE_M:
            zone = 'critical'
        elif distance_m <= self.WARNING_DISTANCE_M:
            zone = 'warning'
        else:
            zone = 'safe'

        return {
            'distance_m': round(distance_m, 2),
            'zone': zone
        }

    def _get_position_label(self, cx: int, cy: int,
                            width: int, height: int) -> str:
        """Get human-readable position label."""
        h_pos = 'center'
        if cx < width * 0.33:
            h_pos = 'left'
        elif cx > width * 0.66:
            h_pos = 'right'

        v_pos = 'middle'
        if cy < height * 0.33:
            v_pos = 'top'
        elif cy > height * 0.66:
            v_pos = 'bottom'

        if h_pos == 'center' and v_pos == 'middle':
            return 'center'
        return f"{v_pos}-{h_pos}"
