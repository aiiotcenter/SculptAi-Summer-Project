
import uuid, shutil, os

def generate_image(prompt):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.join(base_dir,'..','..')

    filename = f"data_{uuid.uuid4()}.png"
    source = os.path.join(project_root,'static','place_holder.png')
    destination = os.path.normpath(os.path.join(project_root,'static','uploads',filename))

    shutil.copy(source,destination)

    return destination

generate_image("")