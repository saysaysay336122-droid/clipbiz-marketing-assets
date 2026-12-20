# 이미 낸 표지의 사진을 살리려고 글자만 지운 바탕을 만든다(원본 사진 주소가 남아 있지 않은 네 장).
import cv2, numpy as np, json
M = {v: k for k, v in json.load(open('w/261221/cards_map.json')).items()}
for k, y0 in (("HC08", 640), ("MN01", 660), ("HN06", 640), ("HN05", 800)):
    im = cv2.imread(f'/home/claude/v5/cards/{M[k]}_0.jpg'); L = im.astype(int)
    box = np.zeros(im.shape[:2], np.uint8)
    for c in ((108, 180, 217), (12, 89, 232)):
        box[y0:][np.abs(L[y0:] - np.array(c)).max(2) < 34] = 255
    box = cv2.morphologyEx(cv2.morphologyEx(box, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8))
    white = np.zeros_like(box); white[y0:][L[y0:].min(2) > 150] = 255
    m = cv2.dilate(box | white, np.ones((23, 23), np.uint8)); m[70:180, 80:440] = 255; m[1180:1330, 80:1010] = 255
    q = cv2.resize(im, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); mq = cv2.resize(m, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_NEAREST)
    f = cv2.resize(cv2.inpaint(q, mq, 5, cv2.INPAINT_TELEA), (1080, 1350), interpolation=cv2.INTER_CUBIC); f = cv2.GaussianBlur(f, (0, 0), 12)
    a = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 5)[..., None]
    cv2.imwrite(f'w/261221/tmp/hero/{k}_flat.png', (im * (1 - a) + f * a).astype(np.uint8))
