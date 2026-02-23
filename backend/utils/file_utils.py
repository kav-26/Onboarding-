import os

def classify_file(filename):
    if "quiz" in filename.lower():
        return "restricted"
    return "public"


def save_file(file, role, base_path):
    category = classify_file(file.filename)

    role_path = os.path.join(base_path, role, category)

    # 🔥 IMPORTANT FIX
    os.makedirs(role_path, exist_ok=True)

    file_path = os.path.join(role_path, file.filename)
    file.save(file_path)

    return category
