from PIL import Image, ImageDraw

def image_checkers(img_w, img_h):
    img = Image.new('L', (img_w, img_h))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, img_w // 2 - 1, img_h // 2 - 1], fill=255)
    draw.rectangle([img_w // 2, img_h // 2, img_w-1, img_h-1], fill=255)
    return img

img = image_checkers(80, 80)
img.save('images/checkers.bmp')
