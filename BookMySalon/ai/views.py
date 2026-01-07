from django.shortcuts import render
from .utils import (
    detect_face_shape,
    recommend_haircuts,
    get_face_shape_details
)

from django.shortcuts import render
from .utils import detect_face_shape, recommend_haircuts, get_face_shape_details
from django.core.files.storage import FileSystemStorage

def ai_upload(request):
    if request.method == "POST":
        image = request.FILES["image"]
        fs = FileSystemStorage()
        filename = fs.save(image.name, image)
        image_path = fs.path(filename)

        face_shape = detect_face_shape(image_path)
        details = get_face_shape_details(face_shape)
        haircuts = recommend_haircuts(face_shape)

        return render(request, "ai/result.html", {
            "face_shape": face_shape,
            "details": details,
            "haircuts": haircuts
        })

    return render(request, "ai/upload_image.html")
