import math


def distance(p1, p2):
    return math.dist(p1, p2)


def detect_face_shape(points):
    """
    Uses facial landmark ratios to classify face shape
    """

    # Key landmark indices (MediaPipe)
    forehead = points[10]
    chin = points[152]
    left_face = points[234]
    right_face = points[454]
    jaw_left = points[172]
    jaw_right = points[397]

    face_length = distance(forehead, chin)
    face_width = distance(left_face, right_face)
    jaw_width = distance(jaw_left, jaw_right)

    ratio = face_length / face_width

    if ratio > 1.5:
        return "Oval"
    elif abs(face_width - face_length) < 20:
        return "Round"
    elif jaw_width > face_width * 0.9:
        return "Square"
    elif face_width > jaw_width * 1.2:
        return "Heart"
    else:
        return "Diamond"
