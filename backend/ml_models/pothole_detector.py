"""
Pothole Detection using YOLOv8
Real-time pothole detection from images and video frames
"""

import torch
import cv2
import numpy as np
from ultralytics import YOLO
from pathlib import Path
import logging
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger(__name__)

class PotholeDetector:
    """
    YOLOv8-based pothole detection model

    Features:
    - Real-time detection from images/video
    - Severity classification (Minor, Moderate, Severe)
    - Depth estimation using perspective analysis
    - Bounding box and segmentation support
    """

    def __init__(
        self,
        model_path: str = "models/pothole_yolov8.pt",
        confidence_threshold: float = 0.6,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        """
        Initialize pothole detector

        Args:
            model_path: Path to trained YOLOv8 model
            confidence_threshold: Minimum confidence for detection
            device: Device to run inference (cuda/cpu)
        """
        self.confidence_threshold = confidence_threshold
        self.device = device

        # Load model
        try:
            if Path(model_path).exists():
                self.model = YOLO(model_path)
                logger.info(f"Loaded custom pothole model from {model_path}")
            else:
                # Fall back to pretrained model for demo
                self.model = YOLO("yolov8n.pt")
                logger.warning(f"Custom model not found. Using YOLOv8n pretrained model.")

            self.model.to(device)
            logger.info(f"Model loaded on {device}")

        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

        # Severity thresholds (based on depth in cm)
        self.severity_thresholds = {
            "minor": (0, 2),      # 0-2 cm
            "moderate": (2, 5),   # 2-5 cm
            "severe": (5, float('inf'))  # >5 cm
        }

    def detect(self, image_path: str) -> Dict:
        """
        Detect potholes in an image

        Args:
            image_path: Path to input image

        Returns:
            Dictionary containing detection results
        """
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return {"detected": False, "error": "Failed to read image"}

            # Run inference
            results = self.model.predict(
                source=image,
                conf=self.confidence_threshold,
                device=self.device,
                verbose=False
            )

            # Process results
            if len(results) == 0 or len(results[0].boxes) == 0:
                return {
                    "detected": False,
                    "confidence": 0.0,
                    "message": "No pothole detected"
                }

            # Get best detection (highest confidence)
            boxes = results[0].boxes
            best_idx = boxes.conf.argmax()

            confidence = float(boxes.conf[best_idx])
            bbox = boxes.xyxy[best_idx].cpu().numpy()

            # Estimate pothole dimensions
            width_pixels = bbox[2] - bbox[0]
            height_pixels = bbox[3] - bbox[1]
            area_pixels = width_pixels * height_pixels

            # Estimate real-world dimensions (requires calibration)
            # Assuming average road width ~3.5 meters in frame
            pixel_to_meter = 3.5 / image.shape[1]
            width_meters = width_pixels * pixel_to_meter
            height_meters = height_pixels * pixel_to_meter
            area_sqm = width_meters * height_meters

            # Estimate depth using aspect ratio heuristic
            # Deeper potholes appear more circular, shallow ones more elliptical
            aspect_ratio = min(width_pixels, height_pixels) / max(width_pixels, height_pixels)
            estimated_depth = self._estimate_depth(aspect_ratio, area_sqm)

            # Classify severity
            severity = self._classify_severity(estimated_depth)

            # Annotate image
            annotated_image = self._draw_annotations(
                image, bbox, confidence, severity, estimated_depth
            )

            # Save annotated image
            annotated_path = image_path.replace(".", "_annotated.")
            cv2.imwrite(annotated_path, annotated_image)

            return {
                "detected": True,
                "confidence": round(confidence, 3),
                "bbox": bbox.tolist(),
                "estimated_area": round(area_sqm, 2),
                "estimated_depth": round(estimated_depth, 2),
                "severity": severity,
                "annotated_image_path": annotated_path,
                "dimensions": {
                    "width_meters": round(width_meters, 2),
                    "height_meters": round(height_meters, 2)
                }
            }

        except Exception as e:
            logger.error(f"Error during detection: {e}")
            return {
                "detected": False,
                "error": str(e)
            }

    def detect_batch(self, image_paths: List[str]) -> List[Dict]:
        """
        Detect potholes in multiple images

        Args:
            image_paths: List of image paths

        Returns:
            List of detection results
        """
        results = []
        for image_path in image_paths:
            result = self.detect(image_path)
            results.append(result)
        return results

    def detect_video_stream(self, video_source: str, frame_skip: int = 5):
        """
        Detect potholes in video stream (for CCTV/dashcam)

        Args:
            video_source: Video file path or camera index
            frame_skip: Process every nth frame

        Yields:
            Detection results for each frame
        """
        cap = cv2.VideoCapture(video_source)
        frame_count = 0

        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break

                # Skip frames for efficiency
                if frame_count % frame_skip != 0:
                    frame_count += 1
                    continue

                # Save frame temporarily
                temp_path = f"/tmp/frame_{frame_count}.jpg"
                cv2.imwrite(temp_path, frame)

                # Detect
                result = self.detect(temp_path)
                result["frame_number"] = frame_count

                yield result

                frame_count += 1

        finally:
            cap.release()

    def _estimate_depth(self, aspect_ratio: float, area: float) -> float:
        """
        Estimate pothole depth using aspect ratio and area

        More circular potholes (aspect_ratio closer to 1) tend to be deeper
        Larger area also correlates with depth

        Args:
            aspect_ratio: Ratio of min to max dimension
            area: Area in square meters

        Returns:
            Estimated depth in cm
        """
        # Simple heuristic model (should be trained on labeled data)
        # depth = base_depth + circularity_factor + area_factor

        base_depth = 2.0  # cm
        circularity_factor = aspect_ratio * 3.0  # Circular -> deeper
        area_factor = min(area * 10, 5.0)  # Larger -> deeper, capped at 5cm

        depth = base_depth + circularity_factor + area_factor

        return min(depth, 15.0)  # Cap at 15cm

    def _classify_severity(self, depth: float) -> str:
        """
        Classify severity based on estimated depth

        Args:
            depth: Estimated depth in cm

        Returns:
            Severity level: minor, moderate, severe
        """
        for severity, (min_depth, max_depth) in self.severity_thresholds.items():
            if min_depth <= depth < max_depth:
                return severity

        return "minor"  # Default

    def _draw_annotations(
        self,
        image: np.ndarray,
        bbox: np.ndarray,
        confidence: float,
        severity: str,
        depth: float
    ) -> np.ndarray:
        """
        Draw bounding box and labels on image

        Args:
            image: Input image
            bbox: Bounding box coordinates [x1, y1, x2, y2]
            confidence: Detection confidence
            severity: Severity level
            depth: Estimated depth

        Returns:
            Annotated image
        """
        annotated = image.copy()

        # Color by severity
        severity_colors = {
            "minor": (0, 255, 0),      # Green
            "moderate": (0, 165, 255),  # Orange
            "severe": (0, 0, 255)       # Red
        }
        color = severity_colors.get(severity, (255, 255, 255))

        # Draw bounding box
        x1, y1, x2, y2 = bbox.astype(int)
        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 3)

        # Draw label
        label = f"{severity.upper()} | {depth:.1f}cm | {confidence:.2f}"

        # Background for text
        (text_width, text_height), _ = cv2.getTextSize(
            label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
        )
        cv2.rectangle(
            annotated,
            (x1, y1 - text_height - 10),
            (x1 + text_width, y1),
            color,
            -1
        )

        # Text
        cv2.putText(
            annotated,
            label,
            (x1, y1 - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2
        )

        return annotated

    def train(
        self,
        data_yaml_path: str,
        epochs: int = 100,
        img_size: int = 640,
        batch_size: int = 16
    ):
        """
        Train or fine-tune the model on custom dataset

        Args:
            data_yaml_path: Path to dataset YAML config
            epochs: Number of training epochs
            img_size: Input image size
            batch_size: Training batch size
        """
        logger.info("Starting model training...")

        results = self.model.train(
            data=data_yaml_path,
            epochs=epochs,
            imgsz=img_size,
            batch=batch_size,
            device=self.device,
            workers=4,
            project="pothole_training",
            name="yolov8_pothole",
            patience=20,
            save=True,
            plots=True
        )

        logger.info("Training completed!")
        return results

    def evaluate(self, data_yaml_path: str):
        """
        Evaluate model on validation dataset

        Args:
            data_yaml_path: Path to dataset YAML config

        Returns:
            Evaluation metrics
        """
        logger.info("Evaluating model...")

        metrics = self.model.val(
            data=data_yaml_path,
            device=self.device
        )

        return {
            "mAP50": metrics.box.map50,
            "mAP50-95": metrics.box.map,
            "precision": metrics.box.mp,
            "recall": metrics.box.mr
        }
