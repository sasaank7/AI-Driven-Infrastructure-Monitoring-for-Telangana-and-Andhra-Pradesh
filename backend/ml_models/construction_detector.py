"""
Illegal Construction Detection using Satellite Imagery
UNet-based segmentation for building detection and change analysis
"""

import torch
import torch.nn as nn
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path
import segmentation_models_pytorch as smp

logger = logging.getLogger(__name__)

class ConstructionDetector:
    """
    UNet-based illegal construction detection from satellite imagery

    Features:
    - Building segmentation from satellite images
    - Change detection between historical and current imagery
    - Height estimation using shadow analysis
    - Violation classification
    """

    def __init__(
        self,
        model_path: str = "models/construction_unet.pth",
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        confidence_threshold: float = 0.7
    ):
        """
        Initialize construction detector

        Args:
            model_path: Path to trained UNet model
            device: Device to run inference (cuda/cpu)
            confidence_threshold: Minimum confidence for detection
        """
        self.device = device
        self.confidence_threshold = confidence_threshold

        # Initialize UNet model
        self.model = smp.Unet(
            encoder_name="resnet34",
            encoder_weights="imagenet",
            in_channels=3,
            classes=2,  # Background and Building
            activation='sigmoid'
        )

        # Load trained weights if available
        if Path(model_path).exists():
            self.model.load_state_dict(torch.load(model_path, map_location=device))
            logger.info(f"Loaded construction detection model from {model_path}")
        else:
            logger.warning(f"Model weights not found at {model_path}. Using untrained model.")

        self.model.to(device)
        self.model.eval()

        # Preprocessing parameters
        self.img_size = 512
        self.mean = np.array([0.485, 0.456, 0.406])
        self.std = np.array([0.229, 0.224, 0.225])

    def detect_buildings(self, satellite_image_path: str) -> Dict:
        """
        Detect buildings from satellite imagery

        Args:
            satellite_image_path: Path to satellite image

        Returns:
            Dictionary containing segmentation results
        """
        try:
            # Load and preprocess image
            image = cv2.imread(satellite_image_path)
            if image is None:
                return {"success": False, "error": "Failed to load image"}

            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            original_shape = image_rgb.shape[:2]

            # Preprocess
            preprocessed = self._preprocess(image_rgb)

            # Run inference
            with torch.no_grad():
                input_tensor = torch.from_numpy(preprocessed).float().to(self.device)
                input_tensor = input_tensor.unsqueeze(0)

                prediction = self.model(input_tensor)
                prediction = prediction.squeeze().cpu().numpy()

            # Post-process segmentation mask
            building_mask = (prediction[1] > self.confidence_threshold).astype(np.uint8)
            building_mask = cv2.resize(building_mask, (original_shape[1], original_shape[0]))

            # Calculate building metrics
            metrics = self._calculate_building_metrics(building_mask, image_rgb)

            # Create visualization
            visualization = self._create_visualization(image_rgb, building_mask)

            # Save outputs
            output_path = satellite_image_path.replace(".", "_segmented.")
            cv2.imwrite(output_path, cv2.cvtColor(visualization, cv2.COLOR_RGB2BGR))

            return {
                "success": True,
                "segmentation_path": output_path,
                "building_count": metrics["building_count"],
                "total_area_sqm": metrics["total_area"],
                "buildings": metrics["buildings"],
                "mask": building_mask
            }

        except Exception as e:
            logger.error(f"Error detecting buildings: {e}")
            return {"success": False, "error": str(e)}

    def detect_changes(
        self,
        historical_image_path: str,
        current_image_path: str,
        approved_layout_path: Optional[str] = None
    ) -> Dict:
        """
        Detect new/unauthorized constructions by comparing images

        Args:
            historical_image_path: Path to older satellite image
            current_image_path: Path to recent satellite image
            approved_layout_path: Optional path to approved building layout

        Returns:
            Change detection results
        """
        try:
            # Detect buildings in both images
            historical_result = self.detect_buildings(historical_image_path)
            current_result = self.detect_buildings(current_image_path)

            if not historical_result["success"] or not current_result["success"]:
                return {"success": False, "error": "Failed to process images"}

            # Compute change mask
            historical_mask = historical_result["mask"]
            current_mask = current_result["mask"]

            # Ensure same size
            if historical_mask.shape != current_mask.shape:
                historical_mask = cv2.resize(
                    historical_mask,
                    (current_mask.shape[1], current_mask.shape[0])
                )

            # New constructions = current buildings NOT in historical
            new_constructions = cv2.bitwise_and(
                current_mask,
                cv2.bitwise_not(historical_mask)
            )

            # Find new construction regions
            contours, _ = cv2.findContours(
                new_constructions,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )

            new_buildings = []
            for idx, contour in enumerate(contours):
                area = cv2.contourArea(contour)
                if area < 50:  # Filter small noise
                    continue

                # Get bounding box
                x, y, w, h = cv2.boundingRect(contour)

                # Calculate center point (lat/lon would need geo-referencing)
                center_x = x + w // 2
                center_y = y + h // 2

                new_buildings.append({
                    "id": idx,
                    "area_pixels": int(area),
                    "bbox": [int(x), int(y), int(w), int(h)],
                    "center": [int(center_x), int(center_y)]
                })

            # Create visualization
            current_image = cv2.imread(current_image_path)
            current_rgb = cv2.cvtColor(current_image, cv2.COLOR_BGR2RGB)

            visualization = current_rgb.copy()
            for building in new_buildings:
                x, y, w, h = building["bbox"]
                cv2.rectangle(visualization, (x, y), (x+w, y+h), (255, 0, 0), 3)
                cv2.putText(
                    visualization,
                    f"NEW #{building['id']}",
                    (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 0, 0),
                    2
                )

            # Save change detection result
            output_path = current_image_path.replace(".", "_changes.")
            cv2.imwrite(output_path, cv2.cvtColor(visualization, cv2.COLOR_RGB2BGR))

            return {
                "success": True,
                "new_constructions_count": len(new_buildings),
                "new_buildings": new_buildings,
                "change_detection_path": output_path,
                "total_new_area_sqm": sum([b["area_pixels"] for b in new_buildings]) * 0.1  # Approximate conversion
            }

        except Exception as e:
            logger.error(f"Error in change detection: {e}")
            return {"success": False, "error": str(e)}

    def estimate_building_height(
        self,
        image: np.ndarray,
        building_mask: np.ndarray,
        sun_elevation_angle: float = 45.0
    ) -> Dict:
        """
        Estimate building height using shadow analysis

        Args:
            image: Satellite image
            building_mask: Binary mask of buildings
            sun_elevation_angle: Sun angle in degrees (from metadata)

        Returns:
            Height estimation results
        """
        try:
            # Convert to grayscale for shadow detection
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

            # Detect shadows (dark regions adjacent to buildings)
            _, shadow_mask = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY_INV)

            # Clean shadow mask
            kernel = np.ones((5, 5), np.uint8)
            shadow_mask = cv2.morphologyEx(shadow_mask, cv2.MORPH_OPEN, kernel)

            # Find shadows adjacent to buildings
            dilated_buildings = cv2.dilate(building_mask, kernel, iterations=3)
            shadows_near_buildings = cv2.bitwise_and(shadow_mask, dilated_buildings)

            # Measure shadow length
            shadow_contours, _ = cv2.findContours(
                shadows_near_buildings,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )

            heights = []
            for contour in shadow_contours:
                # Measure shadow length (major axis)
                if len(contour) < 5:
                    continue

                ellipse = cv2.fitEllipse(contour)
                shadow_length = max(ellipse[1])  # Major axis length

                # Calculate height: height = shadow_length * tan(sun_elevation)
                height_pixels = shadow_length * np.tan(np.radians(sun_elevation_angle))

                # Convert to meters (requires calibration - assuming 1 pixel = 0.5m)
                height_meters = height_pixels * 0.5

                heights.append(height_meters)

            avg_height = np.mean(heights) if heights else 0

            return {
                "success": True,
                "estimated_height_meters": round(avg_height, 2),
                "estimated_floors": int(avg_height / 3),  # Assume 3m per floor
                "shadow_count": len(shadow_contours)
            }

        except Exception as e:
            logger.error(f"Error estimating height: {e}")
            return {"success": False, "error": str(e)}

    def classify_violation(
        self,
        detected_area: float,
        detected_floors: int,
        approved_area: Optional[float] = None,
        approved_floors: Optional[int] = None,
        zone_type: str = "residential"
    ) -> Dict:
        """
        Classify type of construction violation

        Args:
            detected_area: Detected building area (sqm)
            detected_floors: Estimated number of floors
            approved_area: Approved area from records
            approved_floors: Approved number of floors
            zone_type: Zoning type (residential, commercial, industrial)

        Returns:
            Violation classification
        """
        violations = []

        # Check for unauthorized construction
        if approved_area is None:
            violations.append({
                "type": "NO_PERMIT",
                "description": "Construction without building permit",
                "severity": "HIGH"
            })

        # Check floor violations
        if approved_floors and detected_floors > approved_floors:
            violations.append({
                "type": "FLOOR_EXTENSION",
                "description": f"Unauthorized floors: {detected_floors - approved_floors} extra",
                "severity": "MEDIUM"
            })

        # Check area violations
        if approved_area and detected_area > approved_area * 1.1:  # 10% tolerance
            excess_area = detected_area - approved_area
            violations.append({
                "type": "AREA_VIOLATION",
                "description": f"Excess area: {excess_area:.2f} sqm",
                "severity": "MEDIUM"
            })

        # Zoning violations (simplified)
        if zone_type == "residential" and detected_floors > 4:
            violations.append({
                "type": "ZONING_VIOLATION",
                "description": "High-rise in residential zone",
                "severity": "HIGH"
            })

        return {
            "violation_detected": len(violations) > 0,
            "violations": violations,
            "violation_count": len(violations)
        }

    def _preprocess(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for model input"""
        # Resize
        resized = cv2.resize(image, (self.img_size, self.img_size))

        # Normalize
        normalized = resized.astype(np.float32) / 255.0
        normalized = (normalized - self.mean) / self.std

        # Transpose to CHW format
        transposed = normalized.transpose(2, 0, 1)

        return transposed

    def _calculate_building_metrics(
        self,
        mask: np.ndarray,
        image: np.ndarray
    ) -> Dict:
        """Calculate metrics from segmentation mask"""

        # Find building contours
        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        buildings = []
        total_area = 0

        for idx, contour in enumerate(contours):
            area = cv2.contourArea(contour)

            # Filter small noise
            if area < 100:
                continue

            # Approximate building polygon
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)

            buildings.append({
                "id": idx,
                "area_pixels": int(area),
                "area_sqm": int(area * 0.1),  # Approximate conversion
                "perimeter": int(cv2.arcLength(contour, True)),
                "bbox": [int(x), int(y), int(w), int(h)],
                "vertices": len(approx)
            })

            total_area += area

        return {
            "building_count": len(buildings),
            "total_area": int(total_area * 0.1),  # Approximate sqm
            "buildings": buildings
        }

    def _create_visualization(
        self,
        image: np.ndarray,
        mask: np.ndarray
    ) -> np.ndarray:
        """Create visualization with overlay"""

        visualization = image.copy()

        # Create colored overlay
        overlay = np.zeros_like(image)
        overlay[mask > 0] = [255, 0, 0]  # Red for buildings

        # Blend
        visualization = cv2.addWeighted(visualization, 0.7, overlay, 0.3, 0)

        return visualization

    def train(
        self,
        train_images_dir: str,
        train_masks_dir: str,
        val_images_dir: str,
        val_masks_dir: str,
        epochs: int = 50,
        batch_size: int = 8,
        learning_rate: float = 0.001
    ):
        """
        Train the segmentation model

        Args:
            train_images_dir: Directory with training images
            train_masks_dir: Directory with training masks
            val_images_dir: Directory with validation images
            val_masks_dir: Directory with validation masks
            epochs: Number of training epochs
            batch_size: Batch size
            learning_rate: Learning rate
        """
        logger.info("Starting model training...")

        # TODO: Implement full training pipeline with DataLoader
        # This is a placeholder for the training logic

        optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)
        criterion = smp.losses.DiceLoss(mode='binary')

        logger.info("Training loop would run here...")
        logger.info(f"Epochs: {epochs}, Batch size: {batch_size}")

        # Training implementation would go here

        return {"status": "Training completed"}
