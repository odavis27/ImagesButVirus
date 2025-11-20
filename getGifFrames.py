from PIL import Image

def getFrames(path):
    #gif_path = "running-stickman.gif"
    gif_path = path
    #gif_path = "dancing.gif"
    frames = []
    output_path = "first_frame.png"

    total_frame_count = Image.open(gif_path).n_frames
    for i in range(total_frame_count):
        try:
            img = Image.open(gif_path)

            img.seek(i)  # Go to the first frame
            first_frame = img.convert("RGB") # Convert to RGB if necessary
            frames.append(first_frame)
        except Exception as e:
            print(f"An error occurred: {e}")
    return frames
