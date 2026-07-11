from __future__ import annotations

from pathlib import Path
from typing import Any


def save_annotated_image(image_path: str, boxes: list[dict[str, Any]], output_dir: Path) -> str | None:
    try:
        import cv2
    except ImportError:
        return None

    image = cv2.imread(image_path)
    if image is None:
        return None

    output_dir.mkdir(parents=True, exist_ok=True)
    for box in boxes:
        x1, y1, x2, y2 = [int(value) for value in box.get("bbox", [0, 0, 0, 0])]
        class_name = str(box.get("class_name", "object"))
        confidence = float(box.get("confidence", 0))
        color = (0, 0, 255) if class_name.startswith("no_") else (0, 180, 80)
        cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
        cv2.putText(
            image,
            f"{class_name} {confidence:.2f}",
            (x1, max(20, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2,
        )

    output_path = output_dir / f"{Path(image_path).stem}_annotated.jpg"
    cv2.imwrite(str(output_path), image)
    return str(output_path)
