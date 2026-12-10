
"""
Register a person using webcam or an existing image.
"""
import argparse
import re
import shutil
from pathlib import Path

import cv2
import face_recognition

BASE_DIR = Path(__file__).resolve().parent
KNOWN_FACES_DIR = BASE_DIR / "known_faces"
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def safe_filename(name):
    value = re.sub(
        r"[^a-zA-Z0-9_-]+", "_", name.strip().lower()
    ).strip("_")
    if not value:
        raise ValueError("Please provide a valid name.")
    return value


def capture_face(name, samples):
    KNOWN_FACES_DIR.mkdir(exist_ok=True)

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise RuntimeError("Could not open webcam.")

    saved = 0
    base = safe_filename(name)

    # Find the next unused sample number.
    next_number = 1
    while (KNOWN_FACES_DIR / f"{base}_{next_number}.jpg").exists():
        next_number += 1

    print(f"[INFO] Registering {name}.")
    print("[INFO] Face box GREEN = ready. Press SPACE to capture.")
    print("[INFO] Move your face slightly between captures. Q to quit.")

    try:
        while saved < samples:
            ok, frame = camera.read()
            if not ok:
                print("[ERROR] Could not read webcam frame.")
                break

            # Keep a clean copy without boxes or text.
            clean_frame = frame.copy()

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            locations = face_recognition.face_locations(
                rgb, model="hog"
            )

            valid = len(locations) == 1

            for top, right, bottom, left in locations:
                cv2.rectangle(
                    frame,
                    (left, top),
                    (right, bottom),
                    (0, 200, 0) if valid else (0, 0, 220),
                    2
                )

            message = (
                "ONE FACE - PRESS SPACE"
                if valid else "SHOW EXACTLY ONE FACE"
            )

            cv2.putText(
                frame,
                f"{message} ({saved}/{samples})",
                (10, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 200, 0) if valid else (0, 0, 220),
                2
            )

            cv2.imshow("Register Face", frame)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            if key == ord(" ") and valid:
                destination = (
                    KNOWN_FACES_DIR /
                    f"{base}_{next_number}.jpg"
                )

                # Save the original frame, not the displayed overlay.
                success = cv2.imwrite(
                    str(destination), clean_frame
                )

                if success:
                    saved += 1
                    print(
                        f"[SAVED] {destination.name} "
                        f"({saved}/{samples})"
                    )
                    next_number += 1
                else:
                    print("[ERROR] Could not save image.")

    finally:
        camera.release()
        cv2.destroyAllWindows()

    print(f"[INFO] Saved {saved} of {samples} requested samples.")


def register_from_image(name, image_path):
    source = Path(image_path).expanduser().resolve()

    if not source.is_file():
        raise FileNotFoundError(f"Image not found: {source}")

    if source.suffix.lower() not in VALID_EXTENSIONS:
        raise ValueError("Use JPG, JPEG, PNG, or WEBP.")

    image = face_recognition.load_image_file(str(source))
    locations = face_recognition.face_locations(image, model="hog")

    if len(locations) != 1:
        raise ValueError(
            "Image must contain exactly one detectable face."
        )

    KNOWN_FACES_DIR.mkdir(exist_ok=True)

    destination = (
        KNOWN_FACES_DIR /
        f"{safe_filename(name)}{source.suffix.lower()}"
    )

    if destination.exists():
        raise FileExistsError(
            f"{destination.name} already exists."
        )

    shutil.copy2(source, destination)
    print(f"[SAVED] Registered {name}: {destination.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Register a face for attendance."
    )

    parser.add_argument("--name", required=True)
    parser.add_argument("--samples", type=int, default=1)
    parser.add_argument("--image")

    args = parser.parse_args()

    if not 1 <= args.samples <= 20:
        parser.error("--samples must be between 1 and 20")

    try:
        if args.image:
            register_from_image(args.name, args.image)
        else:
            capture_face(args.name, args.samples)

    except (
        ValueError,
        FileNotFoundError,
        FileExistsError,
        RuntimeError
    ) as error:
        parser.error(str(error))
