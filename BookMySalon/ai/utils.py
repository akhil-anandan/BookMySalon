import cv2

# -----------------------------
# Face shape explanations
# -----------------------------
FACE_SHAPE_DETAILS = {
    "Square": {
        "description": "Your face has a strong jawline with nearly equal width and height. Sharp, masculine features.",
        "best": "Textured Crop",
        "reason": "It softens sharp jawlines while maintaining a modern and structured look."
    },
    "Oval": {
        "description": "Your face is well balanced and slightly longer than wide. Most hairstyles suit you.",
        "best": "Pompadour",
        "reason": "It enhances natural balance and adds volume without overpowering facial features."
    },
    "Round": {
        "description": "Your face has softer curves with similar width and height.",
        "best": "High Fade",
        "reason": "It adds height and reduces roundness, creating a sharper appearance."
    }
}

# -----------------------------
# Haircut data
# -----------------------------
HAIRCUT_DATA = {
    "Textured Crop": {
        "image": "haircuts/textured_crop.jpg",
        "type": "Modern",
        "priority": 1,
        "suits": ["Square"]
    },
    "Crew Cut": {
        "image": "haircuts/crew_cut.jpg",
        "type": "Low Maintenance",
        "priority": 2,
        "suits": ["Square", "Oval"]
    },
    "Undercut": {
        "image": "haircuts/undercut.jpg",
        "type": "Bold",
        "priority": 3,
        "suits": ["Square"]
    },
    "Fade": {
        "image": "haircuts/fade.jpg",
        "type": "Trendy",
        "priority": 4,
        "suits": ["Square", "Round"]
    },
    "Pompadour": {
        "image": "haircuts/pompadour.jpg",
        "type": "Classic",
        "priority": 2,
        "suits": ["Oval"]
    }
}

# -----------------------------
# Face shape detection
# -----------------------------
def detect_face_shape(image_path):
    image = cv2.imread(image_path)
    if image is None:
        return "Unknown"

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    if len(faces) == 0:
        return "Unknown"

    x, y, w, h = faces[0]
    ratio = w / h

    if 0.95 <= ratio <= 1.05:
        return "Square"
    elif ratio < 0.95:
        return "Oval"
    else:
        return "Round"

# -----------------------------
# Recommendation logic (TOP 3)
# -----------------------------
def recommend_haircuts(face_shape):
    matches = []

    for name, info in HAIRCUT_DATA.items():
        if face_shape in info["suits"]:
            matches.append({
                "name": name,
                "image": info["image"],
                "type": info["type"],
                "priority": info["priority"]
            })

    # sort by priority
    matches.sort(key=lambda x: x["priority"])

    # only top 3
    top_three = matches[:3]

    best_name = FACE_SHAPE_DETAILS.get(face_shape, {}).get("best")

    for item in top_three:
        item["is_best"] = (item["name"] == best_name)

    return top_three

def get_face_shape_details(face_shape):
    return FACE_SHAPE_DETAILS.get(face_shape, {})
